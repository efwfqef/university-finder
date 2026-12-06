from __future__ import annotations

import collections
import contextlib
import json
import os
import pathlib
import re
import socket
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Literal

import httpx
import pytest
from playwright.sync_api import (
    Browser,
    BrowserContext,
    Page,
    Playwright,
    sync_playwright,
)
from playwright.sync_api import (
    Error as PlaywrightError,
)
from tests.e2e._helpers import BrowserErrorMonitor

E2E_DIR: pathlib.Path = pathlib.Path(__file__).resolve().parent
PROJECT_ROOT: pathlib.Path = E2E_DIR.parents[1]

FaultMode = Literal["http_500", "timeout", "http_200_error", "connection_close"]


def get_free_port() -> int:
    """Allocate an ephemeral free TCP port on 127.0.0.1 without SO_REUSEADDR."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        address = sock.getsockname()
        return int(address[1])


@dataclass
class UvicornServer:
    """Manages an isolated Uvicorn subprocess for university_finder.main:app."""

    port: int
    env_overrides: dict[str, str] = field(default_factory=dict)
    startup_timeout_s: float = 15.0
    _proc: subprocess.Popen[str] | None = field(default=None, init=False, repr=False)
    _logs: collections.deque[str] = field(
        default_factory=lambda: collections.deque(maxlen=200),
        init=False,
        repr=False,
    )
    _drain_thread: threading.Thread | None = field(default=None, init=False, repr=False)

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def start(self) -> None:
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        env.setdefault("UF_OFFLINE_MODE", "1")
        env.update(self.env_overrides)

        cmd = [
            sys.executable,
            "-m",
            "uvicorn",
            "university_finder.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(self.port),
            "--log-level",
            "warning",
        ]
        self._proc = subprocess.Popen(
            cmd,
            cwd=str(PROJECT_ROOT),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        self._drain_thread = threading.Thread(target=self._drain_output, daemon=True)
        self._drain_thread.start()
        self._wait_until_ready()

    def _drain_output(self) -> None:
        if self._proc is None or self._proc.stdout is None:
            return
        for line in self._proc.stdout:
            self._logs.append(line.rstrip("\r\n"))

    def _wait_until_ready(self) -> None:
        deadline = time.monotonic() + self.startup_timeout_s
        health_url = f"{self.base_url}/api/health"
        last_error = "no response"

        with httpx.Client(timeout=1.0, trust_env=False) as probe:
            while time.monotonic() < deadline:
                if self._proc is not None:
                    exit_code = self._proc.poll()
                    if exit_code is not None:
                        log_tail = "\n".join(self._logs)
                        raise RuntimeError(
                            f"Uvicorn exited early with code {exit_code}:\n{log_tail}"
                        )
                try:
                    resp = probe.get(health_url)
                    if resp.status_code == 200 and resp.json().get("status") == "ok":
                        return
                    last_error = f"HTTP {resp.status_code}: {resp.text[:200]}"
                except (httpx.HTTPError, ValueError) as exc:
                    last_error = f"{type(exc).__name__}: {exc}"
                time.sleep(0.1)

        log_tail = "\n".join(self._logs)
        self.stop()
        raise TimeoutError(
            f"Uvicorn did not become ready at {health_url} within {self.startup_timeout_s}s "
            f"(last_error={last_error}). Logs:\n{log_tail}"
        )

    def stop(self) -> None:
        if self._proc is None:
            return
        if self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=5.0)
            except subprocess.TimeoutExpired:
                self._proc.kill()
                self._proc.wait(timeout=5.0)
        if self._drain_thread is not None:
            self._drain_thread.join(timeout=1.0)
        self._proc = None


class _DaemonThreadingHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class MockUpstreamFaultServer:
    """In-process ThreadingHTTPServer simulating HTTP 500, timeouts, and HTTP-200 errors."""

    def __init__(self, mode: FaultMode = "http_500", delay_s: float = 4.5) -> None:
        self.mode: FaultMode = mode
        self.delay_s: float = delay_s
        self.request_count: int = 0
        self.http_200_error_count: int = 0
        self._lock = threading.Lock()
        parent = self

        class _FaultHandler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: object) -> None:
                return

            def _handle_fault(self, is_connect: bool = False) -> None:
                with parent._lock:
                    parent.request_count += 1
                    current_mode = parent.mode
                    current_delay = parent.delay_s

                if current_mode == "timeout":
                    time.sleep(current_delay)
                    return

                if current_mode == "connection_close":
                    self.connection.close()
                    return

                if current_mode == "http_200_error" and not is_connect:
                    payload = json.dumps(
                        {
                            "success": False,
                            "data": None,
                            "errors": [
                                {
                                    "message": "Simulated upstream deprecation error",
                                    "code": "countries.version_deprecated",
                                }
                            ],
                        }
                    ).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(payload)))
                    self.end_headers()
                    self.wfile.write(payload)
                    with parent._lock:
                        parent.http_200_error_count += 1
                    return

                status = 502 if is_connect else 500
                body = b'{"error": "simulated upstream failure"}'
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self) -> None:
                self._handle_fault(is_connect=False)

            def do_POST(self) -> None:
                self._handle_fault(is_connect=False)

            def do_CONNECT(self) -> None:
                self._handle_fault(is_connect=True)

        self._server = _DaemonThreadingHTTPServer(("127.0.0.1", 0), _FaultHandler)
        self.port: int = int(self._server.server_address[1])
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=2.0)


@pytest.fixture(scope="session")
def server_url() -> Iterator[str]:
    """Session-scoped deterministic Uvicorn server running in UF_OFFLINE_MODE=1."""
    server = UvicornServer(port=get_free_port(), env_overrides={"UF_OFFLINE_MODE": "1"})
    server.start()
    try:
        yield server.base_url
    finally:
        server.stop()


@pytest.fixture(scope="session")
def base_url(server_url: str) -> str:
    """Base URL alias compatible with standard Playwright fixtures."""
    return server_url


@pytest.fixture(scope="function")
def api_client(server_url: str) -> Iterator[httpx.Client]:
    """Function-scoped httpx client bound to the session Uvicorn server."""
    with httpx.Client(base_url=server_url, timeout=10.0, trust_env=False) as client:
        yield client


@pytest.fixture(scope="function")
def isolated_server() -> Callable[
    [dict[str, str] | None], contextlib.AbstractContextManager[str]
]:
    """Factory returning a context manager for an isolated secondary Uvicorn server."""

    @contextlib.contextmanager
    def _launch(env_overrides: dict[str, str] | None = None) -> Iterator[str]:
        server = UvicornServer(port=get_free_port(), env_overrides=env_overrides or {})
        server.start()
        try:
            yield server.base_url
        finally:
            server.stop()

    return _launch


@pytest.fixture(scope="function")
def fault_upstream_factory() -> Callable[
    [FaultMode, float], contextlib.AbstractContextManager[MockUpstreamFaultServer]
]:
    """Factory returning a context manager for a fault-injecting local HTTP upstream."""

    @contextlib.contextmanager
    def _launch(
        mode: FaultMode = "http_500",
        delay_s: float = 4.5,
    ) -> Iterator[MockUpstreamFaultServer]:
        srv = MockUpstreamFaultServer(mode=mode, delay_s=delay_s)
        srv.start()
        try:
            yield srv
        finally:
            srv.stop()

    return _launch


@pytest.fixture(scope="session")
def playwright_instance() -> Iterator[Playwright]:
    """Session-scoped Playwright driver."""
    with sync_playwright() as p:
        yield p


def _revision_sort_key(path: pathlib.Path) -> tuple[int, str]:
    match = re.search(r"(\d+)$", path.name)
    rev = int(match.group(1)) if match else -1
    return (rev, path.name)


def _resolve_chromium_fallback_executables() -> list[pathlib.Path]:
    """Locate installed Playwright Chromium/headless-shell executables ordered newest first."""
    roots: list[pathlib.Path] = []
    env_browsers = os.environ.get("PLAYWRIGHT_BROWSERS_PATH", "").strip()
    if env_browsers and env_browsers != "0":
        roots.append(pathlib.Path(env_browsers))
    local_appdata = os.environ.get("LOCALAPPDATA", "").strip()
    if local_appdata:
        roots.append(pathlib.Path(local_appdata) / "ms-playwright")
    roots.append(pathlib.Path.home() / "AppData" / "Local" / "ms-playwright")
    roots.append(pathlib.Path.home() / ".cache" / "ms-playwright")

    seen_roots: set[pathlib.Path] = set()
    unique_roots: list[pathlib.Path] = []
    for root in roots:
        resolved = root.expanduser()
        if resolved not in seen_roots and resolved.is_dir():
            seen_roots.add(resolved)
            unique_roots.append(resolved)

    headless_rel_paths = (
        pathlib.Path("chrome-headless-shell-win64") / "chrome-headless-shell.exe",
        pathlib.Path("chrome-headless-shell-win32") / "chrome-headless-shell.exe",
        pathlib.Path("chrome-headless-shell-linux") / "chrome-headless-shell",
        pathlib.Path("chrome-headless-shell-mac-arm64") / "chrome-headless-shell",
        pathlib.Path("chrome-headless-shell-mac-x64") / "chrome-headless-shell",
    )
    chromium_rel_paths = (
        pathlib.Path("chrome-win64") / "chrome.exe",
        pathlib.Path("chrome-win") / "chrome.exe",
        pathlib.Path("chrome-linux") / "chrome",
        pathlib.Path("chrome-linux64") / "chrome",
        pathlib.Path("chrome-mac-arm64")
        / "Google Chrome for Testing.app"
        / "Contents"
        / "MacOS"
        / "Google Chrome for Testing",
        pathlib.Path("chrome-mac") / "Chromium.app" / "Contents" / "MacOS" / "Chromium",
    )

    candidates: list[pathlib.Path] = []
    for root in unique_roots:
        for dir_glob, rel_paths in (
            ("chromium_headless_shell-*", headless_rel_paths),
            ("chromium-*", chromium_rel_paths),
        ):
            dirs = sorted(
                (p for p in root.glob(dir_glob) if p.is_dir()),
                key=_revision_sort_key,
                reverse=True,
            )
            for rev_dir in dirs:
                for rel in rel_paths:
                    exe = rev_dir / rel
                    if exe.is_file() and exe not in candidates:
                        candidates.append(exe)
    return candidates


def _launch_chromium_with_fallback(playwright_instance: Playwright) -> Browser:
    """Launch default Playwright Chromium or fall back to an installed Chromium/Chrome/Edge."""
    try:
        return playwright_instance.chromium.launch(headless=True)
    except PlaywrightError as primary_exc:
        for exe_path in _resolve_chromium_fallback_executables():
            try:
                return playwright_instance.chromium.launch(
                    executable_path=str(exe_path),
                    headless=True,
                )
            except PlaywrightError:
                continue
        for channel in ("chrome", "msedge"):
            try:
                return playwright_instance.chromium.launch(
                    channel=channel,
                    headless=True,
                )
            except PlaywrightError:
                continue
        raise primary_exc


@pytest.fixture(scope="session")
def browser(playwright_instance: Playwright) -> Iterator[Browser]:
    """Session-scoped headless Chromium browser."""
    launched = _launch_chromium_with_fallback(playwright_instance)
    try:
        yield launched
    finally:
        launched.close()


@pytest.fixture(scope="function")
def page_error_monitor(server_url: str) -> BrowserErrorMonitor:
    """Error monitor instance attached to each function-scoped Playwright Page."""
    return BrowserErrorMonitor(allow_external_request_failures=False, app_origin=server_url)


@pytest.fixture(scope="function")
def page(
    browser: Browser,
    server_url: str,
    page_error_monitor: BrowserErrorMonitor,
) -> Iterator[Page]:
    """Isolated BrowserContext + Page enforcing zero console, page, or network errors."""
    context: BrowserContext = browser.new_context(
        viewport={"width": 1280, "height": 800},
        base_url=server_url,
    )
    current_page: Page = context.new_page()
    current_page.set_default_timeout(10_000)
    current_page.set_default_navigation_timeout(15_000)
    page_error_monitor.attach(current_page)
    try:
        yield current_page
        page_error_monitor.assert_clean()
    finally:
        context.close()
