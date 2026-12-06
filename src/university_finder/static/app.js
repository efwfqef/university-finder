/* University Finder — Interactive Quiz, Explorer, Compare & Detail SPA */
"use strict";

const API = "/api";
const SHORTLIST_KEY = "uf_shortlist";
const CATALOG_CACHE_KEY = "uf_catalog_cache";
const TOTAL_STEPS = 5;

// ===== Internationalization (i18n) =====
const TRANSLATIONS = {
    ru: {
        logo: "🎓 Куда поступать?",
        tagline: "Подбери вуз, колледж и специальность после 9 или 11 класса по всему миру",
        langLabel: "Язык:",
        navQuiz: "Опрос",
        navExplorer: "Каталог",
        navCompare: "Сравнение",
        presetsLabel: "Быстрый старт / Профили:",
        heroTitle: "Найди своё идеальное место для учёбы",
        heroDesc: "Пройди мини-опрос — и мы подберём тебе подходящие вузы, колледжи и специальности по всему миру с учётом бюджета (учёба, проезд, еда, развлечения, активности), расписания, требований и интересов.",
        startQuizBtn: "🚀 Начать опрос",
        step1Title: "🎓 После какого класса ты поступаешь?",
        step1Desc: "Выбери свой образовательный трек:",
        track9th: "После 9 класса (колледж / лицей / программа)",
        track11th: "После 11 класса (бакалавриат / университет)",
        step2Title: "📚 Оцени свои школьные предметы",
        step2Desc: "Поставь оценку от 1 до 5: насколько хорошо знаешь предмет и насколько он тебе нравится.",
        step3Title: "🏃 Любимые активности",
        step3Desc: "Выбери активности, которые тебе интересны вне учёбы:",
        step4Title: "💰 Бюджет на обучение и жизнь",
        step4Desc: "Укажи бюджет на всё (учёба, проезд, питание, развлечения, активности):",
        budgetAmountLabel: "Сумма:",
        budgetPeriodLabel: "Период:",
        budgetCurrencyLabel: "Валюта:",
        step5Title: "🌍 Страна, язык и образ жизни",
        step5Desc: "Выбери предпочтительные страны (оставь пустым для поиска по всему миру):",
        step5LangTitle: "🗣️ Язык обучения",
        step5LangDesc: "Какие языки обучения тебе подходят?",
        step5StyleTitle: "🏙️ Стиль жизни",
        step5StyleDesc: "Что для тебя важно в городе и кампусе?",
        strictCountryLabel: "Строгий фильтр: показывать только выбранные страны",
        prevBtn: "← Назад",
        nextBtn: "Далее →",
        submitBtn: "🔍 Подобрать варианты",
        resultsTitle: "🎯 Твои рекомендации",
        resetQuizBtn: "← Пройти заново",
        resultsCurrencyLabel: "Валюта (Currency):",
        resultsBudgetLabel: "Годовой бюджет (Annual Budget):",
        resultsWithinBudgetLabel: "Только в рамках бюджета (Within budget only)",
        recMajors: "🏫 Рекомендованные специальности",
        recInstitutions: "🏛️ Рекомендованные учебные заведения",
        explorerTitle: "🔎 Каталог вузов и колледжей мира",
        resetExplorerBtn: "↺ Сбросить (Reset)",
        explorerSearchLabel: "Поиск (Search):",
        explorerTrackLabel: "Трек (Track):",
        explorerCountryLabel: "Страна (Country):",
        explorerCurrencyLabel: "Валюта (Currency):",
        explorerMaxBudgetLabel: "Макс. бюджет / год:",
        explorerActivityLabel: "Активность (Activity):",
        compareTitle: "⚖️ Сравнение выбранных вариантов",
        clearShortlistBtn: "Очистить список",
        footerText: "🎓 Куда поступать? — помощник в выборе образования после 9 и 11 класса по всему миру",
    },
    en: {
        logo: "🎓 Global University & College Finder",
        tagline: "Find the best colleges, universities, and majors worldwide after 9th or 11th grade",
        langLabel: "Language:",
        navQuiz: "Quiz",
        navExplorer: "Catalog",
        navCompare: "Compare",
        presetsLabel: "Quick Start / Student Profiles:",
        heroTitle: "Find Your Ideal Study Destination Worldwide",
        heroDesc: "Take our interactive quiz to discover tailored universities, colleges, and majors worldwide — calculated with all living costs (tuition, commute, food, entertainment, activities), admission tracks, and interests.",
        startQuizBtn: "🚀 Start Quiz",
        step1Title: "🎓 Which grade track are you applying from?",
        step1Desc: "Choose your education level track:",
        track9th: "After 9th grade (College / High School / Diploma)",
        track11th: "After 11th grade (Undergraduate / Bachelor's / University)",
        step2Title: "📚 Rate Your School Subjects",
        step2Desc: "Rate each subject from 1 to 5: how well you know it and how much you enjoy it.",
        step3Title: "🏃 Extracurricular Activities & Interests",
        step3Desc: "Select activities and hobbies you want to pursue outside classes:",
        step4Title: "💰 Total Budget (Tuition + Living)",
        step4Desc: "Enter your overall budget covering tuition, transport, meals, leisure, and activities:",
        budgetAmountLabel: "Amount:",
        budgetPeriodLabel: "Period:",
        budgetCurrencyLabel: "Currency:",
        step5Title: "🌍 Destination, Language & Lifestyle",
        step5Desc: "Select preferred study countries (leave empty to explore worldwide):",
        step5LangTitle: "🗣️ Language of Instruction",
        step5LangDesc: "Which languages of study do you prefer?",
        step5StyleTitle: "🏙️ Campus Lifestyle & Environment",
        step5StyleDesc: "What matters to you in a city and university environment?",
        strictCountryLabel: "Strict filter: show only selected countries",
        prevBtn: "← Back",
        nextBtn: "Next →",
        submitBtn: "🔍 Get Recommendations",
        resultsTitle: "🎯 Your Personalized Recommendations",
        resetQuizBtn: "← Start Over",
        resultsCurrencyLabel: "Currency:",
        resultsBudgetLabel: "Annual Budget:",
        resultsWithinBudgetLabel: "Within budget only",
        recMajors: "🏫 Recommended Majors & Career Paths",
        recInstitutions: "🏛️ Recommended Colleges & Universities",
        explorerTitle: "🔎 Worldwide Institutions Directory",
        resetExplorerBtn: "↺ Reset Filters",
        explorerSearchLabel: "Search:",
        explorerTrackLabel: "Track:",
        explorerCountryLabel: "Country:",
        explorerCurrencyLabel: "Currency:",
        explorerMaxBudgetLabel: "Max Annual Budget:",
        explorerActivityLabel: "Activity / Club:",
        compareTitle: "⚖️ Compare Selected Institutions",
        clearShortlistBtn: "Clear Comparison List",
        footerText: "🎓 Global University Finder — guidance for 9th and 11th grade graduates worldwide",
    },
    kz: {
        logo: "🎓 Қайда оқуға түсу керек?",
        tagline: "9 және 11-сыныптан кейін әлем бойынша колледж, университет және мамандық таңдау",
        langLabel: "Тіл:",
        navQuiz: "Сауалнама",
        navExplorer: "Каталог",
        navCompare: "Салыстыру",
        presetsLabel: "Жылдам бастау / Профильдер:",
        heroTitle: "Өзіңізге мінсіз оқу орнын табыңыз",
        heroDesc: "Қысқаша сауалнамадан өтіп, бюджет (оқу, жол жүру, тамақтану, ойын-сауық, үйірмелер), қызығушылықтар мен талаптарды ескере отырып үздік оқу орындарын табыңыз.",
        startQuizBtn: "🚀 Сауалнаманы бастау",
        step1Title: "🎓 Қай сыныптан кейін оқуға түсесіз?",
        step1Desc: "Білім беру бағытын таңдаңыз:",
        track9th: "9-сыныптан кейін (колледж / лицей / бағдарлама)",
        track11th: "11-сыныптан кейін (бакалавриат / университет)",
        step2Title: "📚 Мектеп пәндерін бағалаңыз",
        step2Desc: "Пәнді қаншалықты жақсы білетініңізді және қаншалықты ұнататыныңызды 1-ден 5-ке дейін бағалаңыз.",
        step3Title: "🏃 Сүйікті белсенділіктер мен үйірмелер",
        step3Desc: "Сабақтан тыс уақытта айналысқыңыз келетін бағыттарды таңдаңыз:",
        step4Title: "💰 Оқу және өмір сүру бюджеті",
        step4Desc: "Барлық шығындарды (оқу, жол жүру, тамақтану, ойын-сауық) қамтитын бюджетті көрсетіңіз:",
        budgetAmountLabel: "Сома:",
        budgetPeriodLabel: "Мерзімі:",
        budgetCurrencyLabel: "Валюта:",
        step5Title: "🌍 Ел, оқу тілі және өмір сүру салты",
        step5Desc: "Қалаған елдерді таңдаңыз (бүкіл әлем бойынша іздеу үшін бос қалдырыңыз):",
        step5LangTitle: "🗣️ Оқыту тілі",
        step5LangDesc: "Сізге қай оқыту тілдері қолайлы?",
        step5StyleTitle: "🏙️ Қала және кампус салты",
        step5StyleDesc: "Қала мен кампуста сіз үшін не маңызды?",
        strictCountryLabel: "Қатаң сүзгі: тек таңдалған елдерді көрсету",
        prevBtn: "← Артқа",
        nextBtn: "Алға →",
        submitBtn: "🔍 Ұсыныстарды алу",
        resultsTitle: "🎯 Сізге арналған ұсыныстар",
        resetQuizBtn: "← Қайтадан өту",
        resultsCurrencyLabel: "Валюта:",
        resultsBudgetLabel: "Жылдық бюджет:",
        resultsWithinBudgetLabel: "Тек бюджет шегінде",
        recMajors: "🏫 Ұсынылатын мамандықтар",
        recInstitutions: "🏛️ Ұсынылатын колледждер мен университеттер",
        explorerTitle: "🔎 Әлемдік оқу орындарының каталогы",
        resetExplorerBtn: "↺ Сүзгілерді тазарту",
        explorerSearchLabel: "Іздеу:",
        explorerTrackLabel: "Бағыт:",
        explorerCountryLabel: "Ел:",
        explorerCurrencyLabel: "Валюта:",
        explorerMaxBudgetLabel: "Ең жоғарғы жылдық бюджет:",
        explorerActivityLabel: "Белсенділік:",
        compareTitle: "⚖️ Таңдалған нұсқаларды салыстыру",
        clearShortlistBtn: "Тізімді тазарту",
        footerText: "🎓 Куда поступать? — 9 және 11-сынып түлектеріне арналған әлемдік білім беру көмекшісі",
    }
};

let currentLanguage = "ru";
try {
    currentLanguage = localStorage.getItem("uf_lang") || "ru";
} catch (_) {}
let enabledCostCategories = new Set(["tuition_fees", "travel_commute", "food", "entertainment", "activities"]);

function toggleCostCategory(cat) {
    if (enabledCostCategories.has(cat)) {
        if (enabledCostCategories.size > 1) {
            enabledCostCategories.delete(cat);
        } else {
            const cb = document.getElementById("toggleCost" + cat.charAt(0).toUpperCase() + cat.slice(1).replace(/_([a-z])/g, (_, l) => l.toUpperCase()));
            if (cb) cb.checked = true;
            return;
        }
    } else {
        enabledCostCategories.add(cat);
    }
    if (window._lastRecommendation) {
        renderResults(window._lastRecommendation);
    }
}
window.toggleCostCategory = toggleCostCategory;

const COST_DESCRIPTIONS = {
    tuition_fees: {
        ru: "Оплата академических семестров, лабораторий, библиотеки, учебных ресурсов и экзаменов.",
        en: "Academic semester fees, laboratory access, libraries, study materials, and exams.",
        kz: "Академиялық семестрлер, зертханалар, кітапхана және емтихан төлемдері.",
    },
    travel_commute: {
        ru: "Городской транспорт, студенческий проездной билет (метро, автобусы, трамваи) до кампуса.",
        en: "Local urban transit, student passes (subway, buses, trams), and campus commutes.",
        kz: "Қалалық көлік, кампусқа дейінгі студенттік жол жүру билеті (метро, автобустар).",
    },
    food: {
        ru: "Студенческая столовая, покупка базовых продуктов в супермаркетах и перекусы на кампусе.",
        en: "Campus dining halls, grocery shopping in local supermarkets, and daily lunches.",
        kz: "Студенттік асхана, дүкендерден азық-түлік алу және күнделікті тамақтану.",
    },
    entertainment: {
        ru: "Кинотеатры, встречи с друзьями, кафе, культурные события, музеи, выставки и городской досуг.",
        en: "Cinemas, social gatherings, cafes, cultural events, museums, and leisure.",
        kz: "Кино, достармен кездесу, мәдени іс-шаралар, мұражайлар және демалыс.",
    },
    activities: {
        ru: "Абонемент в спорткомплекс / бассейн, участие в студенческих клубах, хакатонах и секциях.",
        en: "Sports facility / gym passes, clubs, student unions, hackathons, and societies.",
        kz: "Спортзал, бассейн абонементі, студенттік үйірмелер, хакатондар мен секциялар.",
    },
};

const CLUSTER_TRANSLATIONS = {
    "STEM": { ru: "🔬 Точные и технические науки (STEM)", en: "🔬 STEM", kz: "🔬 Нақты және техникалық ғылымдар (STEM)" },
    "Health & Bio": { ru: "🩺 Здравоохранение и био (Health & Bio)", en: "🩺 Health & Bio", kz: "🩺 Денсаулық сақтау және био" },
    "Business & Economics": { ru: "💼 Бизнес и экономика", en: "💼 Business & Economics", kz: "💼 Бизнес және экономика" },
    "Humanities & Social": { ru: "📚 Гуманитарные и социальные науки", en: "📚 Humanities & Social", kz: "📚 Гуманитарлық және әлеуметтік ғылымдар" },
    "Art & Design": { ru: "🎨 Искусство и дизайн", en: "🎨 Art & Design", kz: "🎨 Өнер және дизайн" },
};

const MAJOR_TRANSLATIONS = {
    software_engineering_ai: {
        ru: { name: "Программная инженерия и ИИ", desc: "Разработка масштабируемых программных систем, моделей машинного обучения и сервисов.", careers: "Инженер-программист, ML-инженер, Backend-архитектор, Разработчик продуктов на базе ИИ" },
        en: { name: "Software Engineering & AI", desc: "Design scalable software systems, machine learning models, and developer tools.", careers: "Software Engineer, Machine Learning Engineer, Backend Architect, AI Product Developer" },
        kz: { name: "Бағдарламалық инженерия және ЖИ", desc: "Ауқымды бағдарламалық жүйелерді, машиналық оқыту модельдерін және қызметтерді әзірлеу.", careers: "Бағдарламашы-инженер, ML-инженер, Бэкенд архитектор, ЖИ өнімдерін әзірлеуші" },
    },
    robotics_mechatronics: {
        ru: { name: "Робототехника и мехатроника", desc: "Проектирование механических систем, встраиваемой электроники и автономного управления.", careers: "Инженер-робототехник, Специалист по автоматизации, Инженер встроенных систем, Разработчик дронов" },
        en: { name: "Robotics & Mechatronics", desc: "Combine mechanical systems, embedded electronics, and autonomous control.", careers: "Robotics Engineer, Automation Systems Specialist, Embedded Hardware Engineer, Drone Systems Lead" },
        kz: { name: "Робототехника және мехатроника", desc: "Механикалық жүйелерді, орнатылған электрониканы және автономды басқаруды жобалау.", careers: "Робототехник инженер, Автоматтандыру маманы, Дрон жүйелерін әзірлеуші" },
    },
    data_science_analytics: {
        ru: { name: "Наука о данных и аналитика (Data Science)", desc: "Анализ сложных данных, статистика, прогнозирование и алгоритмы.", careers: "Data Scientist, Количественный аналитик, BI-инженер, Прикладной статистик" },
        en: { name: "Data Science & Analytics", desc: "Extract predictive insights from complex datasets using statistics and code.", careers: "Data Scientist, Quantitative Analyst, BI Engineering Lead, Applied Statistician" },
        kz: { name: "Деректер ғылымы және аналитика (Data Science)", desc: "Күрделі деректерді талдау, статистика, болжау және алгоритмдер.", careers: "Data Scientist, Сандық талдаушы, BI-инженер, Қолданбалы статистик" },
    },
    cybersecurity_networks: {
        ru: { name: "Кибербезопасность и сетевые системы", desc: "Защита облачной инфраструктуры, сетей и ПО от цифровых угроз.", careers: "Инженер по кибербезопасности, Архитектор сетевой защиты, Аналитик угроз, Этичный хакер" },
        en: { name: "Cybersecurity & Networks", desc: "Defend cloud infrastructure, networks, and software against cyber threats.", careers: "Security Analyst, Network Security Architect, SOC Engineer, Threat Intelligence Analyst" },
        kz: { name: "Киберқауіпсіздік және желілік жүйелер", desc: "Бұлттық инфрақұрылымды, желілерді және бағдарламаларды цифрлық қауіптерден қорғау.", careers: "Киберқауіпсіздік инженері, Желілік қорғаныс архитекторы, Қауіпсіздік сарапшысы" },
    },
    mechanical_aerospace_eng: {
        ru: { name: "Машиностроение и аэрокосмическая инженерия", desc: "Проектирование летательных аппаратов, двигателей, спутников и механических систем.", careers: "Аэрокосмический инженер, Конструктор, Системный инженер, Инженер-механик" },
        en: { name: "Mechanical & Aerospace Engineering", desc: "Design high-performance flight vehicles, propulsion systems, and mechanical structures.", careers: "Aerospace Systems Engineer, Propulsion Specialist, Structural Design Engineer, Flight Test Analyst" },
        kz: { name: "Машина жасау және аэроғарыштық инженерия", desc: "Ұшу аппараттарын, қозғалтқыштарды, жерсеріктерді және механикалық жүйелерді жобалау.", careers: "Аэроғарыш инженері, Конструктор, Механик-инженер" },
    },
    architecture_civil_eng: {
        ru: { name: "Архитектура и гражданское строительство", desc: "Проектирование современных зданий, мостов и устойчивой городской инфраструктуры.", careers: "Архитектор, Инженер-строитель, Проектировщик городской среды, BIM-менеджер" },
        en: { name: "Architecture & Civil Engineering", desc: "Design resilient buildings, bridges, and sustainable urban infrastructure.", careers: "Licensed Architect, Structural Civil Engineer, Sustainable Urban Designer, BIM Project Manager" },
        kz: { name: "Сәулет және азаматтық құрылыс", desc: "Заманауи ғимараттарды, көпірлерді және қалалық инфрақұрылымды жобалау.", careers: "Сәулетші, Құрылыс инженері, Қалалық ортаны жобалаушы, BIM-менеджер" },
    },
    biomedical_engineering: {
        ru: { name: "Биомедицинская инженерия", desc: "Создание медицинской техники, протезов, носимых сенсоров и диагностических систем.", careers: "Инженер медтехники, Разработчик протезов, Специалист клинических систем, Биоинженер" },
        en: { name: "Biomedical Engineering", desc: "Build medical imaging devices, prosthetics, wearables, and diagnostic tools.", careers: "Medical Device Engineer, Prosthetics Designer, Clinical Systems Specialist, Bioinformatics Engineer" },
        kz: { name: "Биомедициналық инженерия", desc: "Медициналық техниканы, протездерді, сенсорлар мен диагностикалық жүйелерді жасау.", careers: "Медициналық техника инженері, Протез құрастырушы, Клиникалық жүйе маманы" },
    },
    biotechnology_life_sciences: {
        ru: { name: "Биотехнологии и науки о жизни", desc: "Развитие геномики, биофармацевтики и экологически чистых биопроизводств.", careers: "Ученый-биотехнолог, Аналитик геномики, Инженер биопроцессов, Микробиолог" },
        en: { name: "Biotechnology & Life Sciences", desc: "Advance genomics, molecular therapeutics, and bio-sustainable manufacturing.", careers: "Biotech R&D Scientist, Genomics Analyst, Pharmaceutical Process Engineer, Microbiologist" },
        kz: { name: "Биотехнология және өмір туралы ғылымдар", desc: "Геномиканы, биофармацевтиканы және экологиялық таза биоөндірістерді дамыту.", careers: "Биотехнолог ғалым, Геномика сарапшысы, Биопроцестер инженері" },
    },
    medicine_premed_health: {
        ru: { name: "Медицина, Pre-Med и здравоохранение", desc: "Подготовка к клинической медицине, физиологии и управлению охраной здоровья.", careers: "Врач-терапевт, Хирург, Клинический исследователь, Руководитель в здравоохранении" },
        en: { name: "Medicine & Clinical Health", desc: "Rigorous clinical foundation preparing students for medicine and patient care.", careers: "Clinical Physician, Public Health Director, Epidemiologist, Hospital Administrator" },
        kz: { name: "Медицина және клиникалық денсаулық сақтау", desc: "Клиникалық медицинаға, физиологияға және денсаулық сақтауды басқаруға дайындық.", careers: "Дәрігер-терапевт, Хирург, Клиникалық зерттеуші, Бас дәрігер" },
    },
    psychology_cognitive_science: {
        ru: { name: "Психология и когнитивные науки", desc: "Исследование поведения, работы мозга, когнитивных процессов и принятия решений.", careers: "Клинический психолог, Когнитивный исследователь, UX-исследователь, Поведенческий аналитик" },
        en: { name: "Psychology & Cognitive Science", desc: "Study human cognition, behavioral neuroscience, and psychological intervention.", careers: "Cognitive Scientist, Behavioral Data Analyst, Clinical Psychologist, Human Factors Specialist" },
        kz: { name: "Психология және когнитивтік ғылымдар", desc: "Мінез-құлықты, ми жұмысын, когнитивтік процестерді және шешім қабылдауды зерттеу.", careers: "Клиникалық психолог, Когнитивтік зерттеуші, UX-зерттеуші" },
    },
    economics_fintech: {
        ru: { name: "Экономика и финансовые технологии (FinTech)", desc: "Финансовые рынки, макроэкономика, банковские платформы и цифровые финансы.", careers: "Финансовый аналитик, Инвестиционный консультант, Риск-менеджер, FinTech-разработчик" },
        en: { name: "Economics & FinTech", desc: "Examine macroeconomic forces, monetary policy, and algorithmic trading systems.", careers: "Investment Strategist, FinTech Analyst, Central Bank Economist, Quantitative Portfolio Associate" },
        kz: { name: "Экономика және қаржылық технологиялар (FinTech)", desc: "Қаржы нарықтары, макроэкономика, банктік платформалар және цифрлық қаржы.", careers: "Қаржы сарапшысы, Инвестициялық кеңесші, Тәуекел-менеджер" },
    },
    international_business_mgmt: {
        ru: { name: "Международный бизнес и менеджмент", desc: "Управление глобальными цепочками поставок, организациями и международная торговля.", careers: "Менеджер международных проектов, Консультант по стратегиям, Менеджер цепей поставок, Бизнес-аналитик" },
        en: { name: "International Business & Management", desc: "Lead multinational enterprises, cross-border commerce, and organizational transformation.", careers: "Management Consultant, International Trade Director, Global Supply Chain Strategist, Venture Operator" },
        kz: { name: "Халықаралық бизнес және менеджмент", desc: "Жаһандық жеткізу тізбектерін, халықаралық сауданы және кәсіпорындарды басқару.", careers: "Халықаралық жобалар менеджері, Стратегиялық кеңесші, Бизнес-сарапшы" },
    },
    law_international_relations: {
        ru: { name: "Право и международные отношения", desc: "Юриспруденция, дипломатия, международное право и геополитический анализ.", careers: "Юрист, Дипломатический атташе, Аналитик по международным отношениям, Специалист по комплаенсу" },
        en: { name: "Law & International Relations", desc: "Analyze treaties, diplomatic diplomacy, human rights conventions, and jurisprudence.", careers: "International Lawyer, Diplomatic Attaché, Policy Advisor, Compliance Counsel" },
        kz: { name: "Құқық және халықаралық қатынастар", desc: "Заңтану, дипломатия, халықаралық құқық және геосаяси талдау.", careers: "Заңгер, Дипломатиялық атташе, Халықаралық қатынастар сарапшысы" },
    },
    entrepreneurship_product_mgmt: {
        ru: { name: "Предпринимательство и управление продуктом", desc: "Запуск стартапов, масштабирование бизнес-моделей и создание цифровых продуктов.", careers: "Основатель стартапа, Product Manager, Менеджер по инновациям, Венчурный аналитик" },
        en: { name: "Entrepreneurship & Product Management", desc: "Scale high-growth startup ventures, discover market fit, and steer product lifecycles.", careers: "Startup Founder, Product Manager, Growth Lead, Innovation Director" },
        kz: { name: "Кәсіпкерлік және өнімді басқару", desc: "Стартаптарды іске қосу, бизнес-модельдерді ауқымдау және цифрлық өнімдер жасау.", careers: "Стартап негізін қалаушы, Product Manager, Инновация менеджері" },
    },
    ux_digital_product_design: {
        ru: { name: "UX/UI и дизайн цифровых продуктов", desc: "Проектирование интерфейсов, пользовательского опыта, дизайн-систем и анимации.", careers: "Product Designer, UX/UI Дизайнер, Исследователь пользовательского опыта, Арт-директор" },
        en: { name: "UX & Digital Product Design", desc: "Design human-centered web and mobile experiences, micro-interactions, and design systems.", careers: "Product Designer, Senior UX Researcher, Design Systems Architect, Design Director" },
        kz: { name: "UX/UI және цифрлық өнімдер дизайны", desc: "Интерфейстерді, пайдаланушы тәжірибесін және дизайн жүйелерін жобалау.", careers: "Product Designer, UX/UI Дизайнер, Арт-директор" },
    },
    media_film_graphic_arts: {
        ru: { name: "Медиа, кино и графические искусства", desc: "Кинопроизводство, цифровая анимация, журналистика и визуальный сторителлинг.", careers: "Режиссер / Видеомонтажер, Моушн-дизайнер, Креативный продюсер, Цифровой журналист" },
        en: { name: "Media, Film & Graphic Arts", desc: "Produce compelling cinematic narratives, documentary broadcasts, and multi-platform media.", careers: "Cinematographer, Digital Animator, Media Producer, Visual Journalist" },
        kz: { name: "Медиа, кино және графикалық өнер", desc: "Кино өндірісі, цифрлық анимация, журналистика және визуалды сторителлинг.", careers: "Режиссер / Видеомонтаждаушы, Моушн-дизайнер, Креативті продюсер" },
    },
    culinary_hospitality_mgmt: {
        ru: { name: "Кулинарное искусство и гостиничный бизнес", desc: "Высокая кухня, ресторанный и отельный менеджмент международного уровня.", careers: "Шеф-повар, Управляющий отелем / рестораном, Сомелье, Организатор мероприятий" },
        en: { name: "Culinary Arts & Hospitality Management", desc: "Master culinary gastronomy, wine pairing, and luxury hotel service operations.", careers: "Executive Chef, Hospitality Operations Director, Food & Beverage Director, Resort Manager" },
        kz: { name: "Аспаздық өнер және қонақүй бизнесі", desc: "Жоғары аспаздық шеберлік, мейрамхана және халықаралық қонақүй менеджменті.", careers: "Бас аспаз (Шеф), Қонақүй / мейрамхана басқарушысы, Менеджер" },
    },
    sports_science_kinesiology: {
        ru: { name: "Спортивная наука и кинезиология", desc: "Физиология спорта, подготовка атлетов, реабилитация и спортивный менеджмент.", careers: "Спортивный физиолог, Тренер атлетов, Реабилитолог, Менеджер спортивных клубов" },
        en: { name: "Sports Science & Kinesiology", desc: "Optimize elite human movement, neuromuscular rehabilitation, and athlete conditioning.", careers: "Strength & Conditioning Coach, Biomechanist, Rehabilitation Specialist, Sports Team Director" },
        kz: { name: "Спорт ғылымы және кинезиология", desc: "Спорт физиологиясы, атлеттерді дайындау, сауықтыру және спорт менеджменті.", careers: "Спорт физиологы, Жаттықтырушы, Реабилитолог, Спорт клубының менеджері" },
    },
    environmental_earth_science: {
        ru: { name: "Экология и науки об окружающей среде", desc: "Климатические системы, мониторинг экологии, возобновляемая энергетика и устойчивое развитие.", careers: "Эколог, Специалист по климатической политике, Консультант по устойчивому развитию (ESG), Гидролог" },
        en: { name: "Environmental & Earth Sciences", desc: "Tackle biodiversity conservation, hydrological modeling, and climate mitigation.", careers: "Environmental Scientist, Hydrologist, Sustainability Officer, Climate Risk Analyst" },
        kz: { name: "Экология және қоршаған орта туралы ғылымдар", desc: "Климаттық жүйелер, экологияны бақылау, жаңартылатын энергия және тұрақты даму.", careers: "Эколог, Климаттық саясат маманы, ESG кеңесшісі" },
    },
    modern_languages_linguistics: {
        ru: { name: "Современные языки и прикладная лингвистика", desc: "Изучение языков, синхронный перевод, компьютерная лингвистика и межкультурные коммуникации.", careers: "Синхронный переводчик, Специалист по локализации, Лингвист данных (NLP), Международный координатор" },
        en: { name: "Modern Languages & Applied Linguistics", desc: "Investigate syntactic structures, computational NLP, translation theory, and multilingual culture.", careers: "Conference Interpreter, Localization Director, Computational Linguist, Cultural Attaché" },
        kz: { name: "Заманауи тілдер және қолданбалы лингвистика", desc: "Тілдерді үйрену, ілеспе аударма, компьютерлік лингвистика және мәдениетаралық қарым-қатынас.", careers: "Ілеспе аудармашы, Локализация маманы, Деректер лингвисі (NLP)" },
    },
};

function translateReason(str, lang) {
    if (!str || lang !== "ru") return str;
    return str
        .replace(/^Exploratory post-9th fit in STEM: (.*)$/, "Подходит после 9 класса в направлении STEM: $1")
        .replace(/^Exploratory post-9th fit in Health & Bio: (.*)$/, "Подходит после 9 класса в сфере медицины и био: $1")
        .replace(/^Exploratory post-9th fit in Art & Design: (.*)$/, "Подходит после 9 класса в искусстве и дизайне: $1")
        .replace(/^Exploratory post-9th fit in Business & Economics: (.*)$/, "Подходит после 9 класса в бизнесе и экономике: $1")
        .replace(/^Exploratory post-9th fit in Humanities & Social: (.*)$/, "Подходит после 9 класса в гуманитарных науках: $1")
        .replace(/^High subject mastery alignment in (.*)$/, "Отличное знание профильных предметов: $1")
        .replace(/^Strong activity alignment with (.*)$/, "Высокое совпадение с любимыми активностями: $1")
        .replace(/^Core subject quadrant alignment: (.*)$/, "Точное попадание в ключевые предметы: $1")
        .replace(/^Budget-friendly option: (.*)$/, "Доступно по бюджету: $1");
}

function translateCaution(str, lang) {
    if (!str || lang !== "ru") return str;
    return str
        .replace(/^Language mismatch: taught in (.*)\.$/, "Внимание: язык обучения — $1 (может потребоваться языковая подготовка).")
        .replace(/^Tuition stretch: (.*)$/, "Бюджет впритирку: $1")
        .replace(/^Budget exceeded: (.*)$/, "Превышает указанный бюджет: $1")
        .replace(/^Intensive study load: (.*)$/, "Высокая учебная нагрузка: $1")
        .replace(/^Strict prerequisites required: (.*)$/, "Требуются строгие академические пререквизиты: $1");
}

// ===== Subject, Preset, Activity & Country Translations =====
const SUBJECT_TRANSLATIONS = {
    mathematics: {
        ru: { name: "Математика", desc: "Алгебра, мат. анализ, теория вероятностей и логика." },
        en: { name: "Mathematics", desc: "Algebra, calculus, probability, and logical proof foundations." },
        kz: { name: "Математика", desc: "Алгебра, математикалық талдау, ықтималдық және логика." },
    },
    physics: {
        ru: { name: "Физика", desc: "Механика, электромагнетизм, оптика и энергосистемы." },
        en: { name: "Physics", desc: "Mechanics, electromagnetism, optics, and energy systems." },
        kz: { name: "Физика", desc: "Механика, электромагнетизм, оптика және энергия жүйелері." },
    },
    chemistry: {
        ru: { name: "Химия", desc: "Строение вещества, реакции, материалы и органический синтез." },
        en: { name: "Chemistry", desc: "Matter, chemical reactions, materials, and organic synthesis." },
        kz: { name: "Химия", desc: "Зат құрылымы, химиялық реакциялар, органикалық синтез." },
    },
    biology: {
        ru: { name: "Биология", desc: "Генетика, физиология человека, микробиология и экосистемы." },
        en: { name: "Biology", desc: "Genetics, human physiology, microbiology, and ecosystems." },
        kz: { name: "Биология", desc: "Генетика, адам физиологиясы, микробиология және экожүйелер." },
    },
    computer_science: {
        ru: { name: "Информатика и IT", desc: "Алгоритмы, программирование, архитектура ПО и искусственный интеллект." },
        en: { name: "Computer Science", desc: "Algorithms, programming, software architecture, and AI." },
        kz: { name: "Информатика және IT", desc: "Алгоритмдер, бағдарламалау, БҚ архитектурасы және жасанды интеллект." },
    },
    literature_writing: {
        ru: { name: "Литература и письмо", desc: "Анализ текстов, ораторское мастерство, сторителлинг и эссе." },
        en: { name: "Literature & Writing", desc: "Critical reading, rhetoric, storytelling, and persuasive writing." },
        kz: { name: "Әдебиет және жазу", desc: "Мәтінді талдау, шешендік өнер, эссе жазу және риторика." },
    },
    history_social: {
        ru: { name: "История и обществознание", desc: "Всемирная история, общество, политология и правовые институты." },
        en: { name: "History & Social Studies", desc: "World history, civilizations, political science, and legal traditions." },
        kz: { name: "Тарих және қоғамтану", desc: "Дүниежүзі тарихы, қоғам, саясаттану және құқықтық жүйелер." },
    },
    economics_business: {
        ru: { name: "Экономика и бизнес", desc: "Микро- и макроэкономика, финансовая грамотность, рынки и бизнес." },
        en: { name: "Economics & Business", desc: "Microeconomics, macro models, financial literacy, and trade." },
        kz: { name: "Экономика және бизнес", desc: "Микро және макроэкономика, қаржылық сауаттылық, нарық және кәсіпкерлік." },
    },
    art_design: {
        ru: { name: "Искусство и дизайн", desc: "Визуальные искусства, основы композиции, цифровой дизайн и креатив." },
        en: { name: "Art & Design", desc: "Visual composition, sketching, digital illustration, and media foundations." },
        kz: { name: "Өнер және дизайн", desc: "Бейнелеу өнері, композиция негіздері, цифрлық дизайн." },
    },
    foreign_languages: {
        ru: { name: "Иностранные языки", desc: "Грамматика, разговорная речь, перевод и межкультурная коммуникация." },
        en: { name: "Foreign Languages", desc: "Linguistic structures, grammar, conversational fluency, and intercultural skills." },
        kz: { name: "Шет тілдері", desc: "Тіл құрылымы, грамматика, сөйлеу дағдылары және мәдениетаралық қарым-қатынас." },
    },
    geography_earth: {
        ru: { name: "География и науки о Земле", desc: "Физическая география, экология, урбанистика и климат." },
        en: { name: "Geography & Earth Sciences", desc: "Physical geography, GIS mapping, urban topologies, and environmental climate systems." },
        kz: { name: "География және Жер туралы ғылымдар", desc: "Физикалық география, экология, урбанистика және климат." },
    },
    pe_sports: {
        ru: { name: "Физкультура и спорт", desc: "Физическая подготовка, командные виды спорта и здоровый образ жизни." },
        en: { name: "Physical Education & Sports", desc: "Athletic conditioning, kinesiology, motor skills, and wellness." },
        kz: { name: "Дене шынықтыру және спорт", desc: "Дене шынықтыру, командалық спорт, кинезиология және салауатты өмір." },
    },
};

const PRESET_TRANSLATIONS = {
    "preset-9th": {
        ru: { label: "9 класс: IT, Робототехника и Инженерия", desc: "Интерес к математике и IT для поступления в колледж" },
        en: { label: "9th Grade: Tech & Robotics Explorer", desc: "Strong math/CS curiosity looking for tech hub colleges" },
        kz: { label: "9-сынып: IT, Робототехника және Инженерия", desc: "Колледжге түсу үшін математика мен IT-ге қызығушылық" },
    },
    "preset-11th": {
        ru: { label: "11 класс: Биомедицина и Здравоохранение", desc: "Поступление в вузы на медицину и биотехнологии" },
        en: { label: "11th Grade: Bio & Global Health", desc: "University track in medicine and biotech" },
        kz: { label: "11-сынып: Биомедицина және Денсаулық сақтау", desc: "Медицина және биотехнология бойынша университетке түсу" },
    },
    "preset-culinary": {
        ru: { label: "9 класс: Дизайн и Кулинария (Бюджетный)", desc: "Творческие и практические специальности с доступным бюджетом" },
        en: { label: "9th Grade: Design & Culinary (Budget)", desc: "Creative hands-on programs with moderate budget" },
        kz: { label: "9-сынып: Дизайн және Аспаздық (Қолжетімді)", desc: "Шығармашылық және практикалық мамандықтар" },
    },
};

const ACTIVITY_TRANSLATIONS = {
    robotics_coding: {
        ru: "🤖 Робототехника и программирование",
        en: "🤖 Robotics & Coding",
        kz: "🤖 Робототехника және бағдарламалау",
    },
    sports_athletics: {
        ru: "⚽ Спорт и атлетика",
        en: "⚽ Sports & Athletics",
        kz: "⚽ Спорт және жеңіл атлетика",
    },
    debate_mun: {
        ru: "🎤 Дебаты и Модель ООН",
        en: "🎤 Debate & Model UN",
        kz: "🎤 Пікірсайыс және БҰҰ Моделі",
    },
    music_theater: {
        ru: "🎭 Музыка и театр",
        en: "🎭 Music & Theater",
        kz: "🎭 Музыка және театр",
    },
    volunteering_community: {
        ru: "🤝 Волонтерство и помощь обществу",
        en: "🤝 Volunteering & Community",
        kz: "🤝 Волонтерлік және қоғамдық көмек",
    },
    entrepreneurship: {
        ru: "💡 Предпринимательство и стартапы",
        en: "💡 Entrepreneurship & Startups",
        kz: "💡 Кәсіпкерлік және стартаптар",
    },
    art_media: {
        ru: "🎨 Медиа, арт и дизайн",
        en: "🎨 Visual Arts & Digital Media",
        kz: "🎨 Медиа, өнер және дизайн",
    },
    research_olympiads: {
        ru: "🔬 Наука и олимпиады",
        en: "🔬 Academic Olympiads & Research",
        kz: "🔬 Ғылым және олимпиадалар",
    },
    outdoor_travel: {
        ru: "🏕️ Путешествия и экспедиции",
        en: "🏕️ Outdoor & Expedition Travel",
        kz: "🏕️ Саяхат және экспедициялар",
    },
    culinary_hospitality: {
        ru: "🍳 Кулинария и ресторанное дело",
        en: "🍳 Culinary & Hospitality Club",
        kz: "🍳 Аспаздық және мейрамхана ісі",
    },
    gaming_esports: {
        ru: "🎮 Киберспорт и игровая индустрия",
        en: "🎮 Gaming & Esports Strategy",
        kz: "🎮 Киберспорт және ойын индустриясы",
    },
    student_government: {
        ru: "🏛️ Студсовет и лидерство",
        en: "🏛️ Student Council & Leadership",
        kz: "🏛️ Студенттік кеңес және көшбасшылық",
    },
};

const COUNTRY_TRANSLATIONS = {
    US: { ru: "🇺🇸 США (United States)", en: "🇺🇸 United States (US)", kz: "🇺🇸 АҚШ (US)" },
    DE: { ru: "🇩🇪 Германия (Germany)", en: "🇩🇪 Germany (DE)", kz: "🇩🇪 Германия (DE)" },
    CA: { ru: "🇨🇦 Канада (Canada)", en: "🇨🇦 Canada (CA)", kz: "🇨🇦 Канада (CA)" },
    GB: { ru: "🇬🇧 Великобритания (UK)", en: "🇬🇧 United Kingdom (GB)", kz: "🇬🇧 Ұлыбритания (GB)" },
    AU: { ru: "🇦🇺 Австралия (Australia)", en: "🇦🇺 Australia (AU)", kz: "🇦🇺 Австралия (AU)" },
    JP: { ru: "🇯🇵 Япония (Japan)", en: "🇯🇵 Japan (JP)", kz: "🇯🇵 Жапония (JP)" },
    SG: { ru: "🇸🇬 Сингапур (Singapore)", en: "🇸🇬 Singapore (SG)", kz: "🇸🇬 Сингапур (SG)" },
    NL: { ru: "🇳🇱 Нидерланды (Netherlands)", en: "🇳🇱 Netherlands (NL)", kz: "🇳🇱 Нидерланд (NL)" },
    FR: { ru: "🇫🇷 Франция (France)", en: "🇫🇷 France (FR)", kz: "🇫🇷 Франция (FR)" },
    CH: { ru: "🇨🇭 Швейцария (Switzerland)", en: "🇨🇭 Switzerland (CH)", kz: "🇨🇭 Швейцария (CH)" },
    CZ: { ru: "🇨🇿 Чехия (Czech Republic)", en: "🇨🇿 Czech Republic (CZ)", kz: "🇨🇿 Чехия (CZ)" },
    PL: { ru: "🇵🇱 Польша (Poland)", en: "🇵🇱 Poland (PL)", kz: "🇵🇱 Польша (PL)" },
    KR: { ru: "🇰🇷 Южная Корея (South Korea)", en: "🇰🇷 South Korea (KR)", kz: "🇰🇷 Оңтүстік Корея (KR)" },
    IE: { ru: "🇮🇪 Ирландия (Ireland)", en: "🇮🇪 Ireland (IE)", kz: "🇮🇪 Ирландия (IE)" },
};

const LANGUAGE_NAME_TRANSLATIONS = {
    English: { ru: "🇬🇧 Английский (English)", en: "🇬🇧 English", kz: "🇬🇧 Ағылшын тілі (English)" },
    German: { ru: "🇩🇪 Немецкий (Deutsch)", en: "🇩🇪 German (Deutsch)", kz: "🇩🇪 Неміс тілі (Deutsch)" },
    French: { ru: "🇫🇷 Французский (Français)", en: "🇫🇷 French (Français)", kz: "🇫🇷 Француз тілі (Français)" },
    Japanese: { ru: "🇯🇵 Японский (日本語)", en: "🇯🇵 Japanese (日本語)", kz: "🇯🇵 Жапон тілі (日本語)" },
    Korean: { ru: "🇰🇷 Корейский (한국어)", en: "🇰🇷 Korean (한국어)", kz: "🇰🇷 Корей тілі (한국어)" },
    Czech: { ru: "🇨🇿 Чешский (Čeština)", en: "🇨🇿 Czech (Čeština)", kz: "🇨🇿 Чех тілі (Čeština)" },
    Polish: { ru: "🇵🇱 Польский (Polski)", en: "🇵🇱 Polish (Polski)", kz: "🇵🇱 Поляк тілі (Polski)" },
    Dutch: { ru: "🇳🇱 Нидерландский (Nederlands)", en: "🇳🇱 Dutch (Nederlands)", kz: "🇳🇱 Нидерланд тілі (Nederlands)" },
};

const LIFESTYLE_TRANSLATIONS = {
    "large-metro": { ru: "🏙️ Большой мегаполис", en: "🏙️ Large Metro", kz: "🏙️ Үлкен мегаполис" },
    "campus-town": { ru: "🏫 Студенческий городок", en: "🏫 Campus Town", kz: "🏫 Студенттік қалашық" },
    "mild-climate": { ru: "☀️ Мягкий и теплый климат", en: "☀️ Mild Climate", kz: "☀️ Жұмсақ әрі жылы климат" },
    "four-seasons": { ru: "🍂 Четыре сезона года", en: "🍂 Four Distinct Seasons", kz: "🍂 Жылдың төрт мезгілі" },
    "english-friendly": { ru: "🇬🇧 Англоязычная среда", en: "🇬🇧 English-Friendly", kz: "🇬🇧 Ағылшын тілді орта" },
    "part-time-work-friendly": { ru: "💼 Возможность подработки", en: "💼 Part-Time Work Allowed", kz: "💼 Қосымша жұмыс істеу мүмкіндігі" },
    "low-tuition": { ru: "💲 Доступная стоимость обучения", en: "💲 Low / Affordable Tuition", kz: "💲 Қолжетімді оқу ақысы" },
    "tech-hub": { ru: "💻 Технологический хаб / IT-индустрия", en: "💻 Tech Hub / Innovation Center", kz: "💻 Технологиялық хаб / IT орталығы" },
};

function setLanguage(lang) {
    if (!TRANSLATIONS[lang]) lang = "ru";
    currentLanguage = lang;
    try {
        localStorage.setItem("uf_lang", lang);
    } catch (_) {}

    document.querySelectorAll(".lang-btn").forEach(btn => {
        btn.classList.remove("active");
    });
    const activeBtn = document.getElementById("lang" + lang.charAt(0).toUpperCase() + lang.slice(1));
    if (activeBtn) activeBtn.classList.add("active");

    const dict = TRANSLATIONS[lang] || TRANSLATIONS.ru;
    document.querySelectorAll("[data-i18n]").forEach(el => {
        const key = el.getAttribute("data-i18n");
        if (dict[key]) {
            el.textContent = dict[key];
        }
    });

    const progEl = document.getElementById("progressText");
    if (progEl) {
        if (lang === "en") progEl.textContent = `Step ${currentStep} of ${TOTAL_STEPS}`;
        else if (lang === "kz") progEl.textContent = `${currentStep} / ${TOTAL_STEPS} қадам`;
        else progEl.textContent = `Шаг ${currentStep} из ${TOTAL_STEPS}`;
    }

    if (quizOptions) {
        renderPresets();
        renderSubjects();
        renderActivities();
        renderCountries();
        renderLanguages();
        renderLifestyle();
        populateFilterSelects();
    }
}
window.setLanguage = setLanguage;

let quizOptions = null;
let gradeTrack = null;
let subjectRatings = {};
let selectedActivities = new Set();
let selectedCountries = new Set();
let selectedLanguages = new Set();
let selectedLifestyle = new Set();
let currentStep = 1;
let lastSubmission = null;
let allInstitutionsCache = {};
let allInstitutionsList = [];
let shortlistIds = [];
let explorerAbort = null;
let explorerDebounce = null;
let explorerCurrency = "USD";

const LIFESTYLE_LABELS = {
    "large-metro": "🏙️ Большой город",
    "campus-town": "🏫 Кампусный городок",
    "mild-climate": "☀️ Мягкий климат",
    "four-seasons": "🍂 Четыре сезона",
    "english-friendly": "🇬🇧 Англоязычная среда",
    "part-time-work-friendly": "💼 Можно подрабатывать",
    "low-tuition": "💲 Доступное обучение",
    "tech-hub": "💻 Технологический хаб",
};

const BUDGET_FIT_LABELS = {
    within_budget: { text: "В бюджете (Within budget)", cls: "success" },
    stretch: { text: "На пределе (Stretch)", cls: "warning" },
    over_budget: { text: "Выше бюджета (Over budget)", cls: "danger" },
};

const COST_LABELS = {
    tuition_fees: "Обучение (Tuition)",
    travel_commute: "Проезд (Travel / Commute)",
    food: "Питание (Food)",
    entertainment: "Развлечения (Entertainment)",
    activities: "Активности (Activities)",
};

function esc(value) {
    if (value === null || value === undefined) return "";
    return String(value)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

// ===== Shortlist Persistence =====
function loadShortlist() {
    try {
        const raw = localStorage.getItem(SHORTLIST_KEY);
        if (!raw) {
            shortlistIds = [];
            return;
        }
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed)) {
            shortlistIds = parsed.filter(id => typeof id === "string" && id.trim().length > 0);
        } else {
            shortlistIds = [];
        }
    } catch {
        shortlistIds = [];
    }
    updateShortlistBadge();
}

function saveShortlist() {
    try {
        localStorage.setItem(SHORTLIST_KEY, JSON.stringify(shortlistIds));
    } catch {
        // Ignore storage quota errors cleanly
    }
    updateShortlistBadge();
}

function updateShortlistBadge() {
    const el = document.getElementById("shortlistCount");
    if (el) el.textContent = String(shortlistIds.length);
}

function toggleShortlist(instId) {
    const idx = shortlistIds.indexOf(instId);
    if (idx >= 0) {
        shortlistIds.splice(idx, 1);
    } else {
        shortlistIds.push(instId);
    }
    saveShortlist();
    syncShortlistButtons();
    if (document.getElementById("compare").classList.contains("active")) {
        renderCompare();
    }
}

function clearShortlist() {
    shortlistIds = [];
    saveShortlist();
    syncShortlistButtons();
    renderCompare();
}

function syncShortlistButtons() {
    const activeSet = new Set(shortlistIds);
    document.querySelectorAll('[data-testid^="shortlist-toggle-"]').forEach(btn => {
        const id = btn.dataset.instId;
        const on = activeSet.has(id);
        btn.classList.toggle("active", on);
        btn.setAttribute("aria-pressed", on ? "true" : "false");
        btn.textContent = on ? "★ В сравнении" : "☆ Сравнить";
    });
}

// ===== Navigation =====
function showSection(id) {
    document.querySelectorAll(".section").forEach(s => s.classList.remove("active"));
    const el = document.getElementById(id);
    if (el) el.classList.add("active");

    // Keep card testids active only in the currently visible view so Playwright `.first` never hits a hidden card
    if (id !== "results") {
        const resList = document.getElementById("institutionsList");
        if (resList) resList.innerHTML = "";
    } else if (window._lastRecommendation) {
        const resList = document.getElementById("institutionsList");
        if (resList && resList.children.length === 0) {
            renderResults(window._lastRecommendation);
        }
    }
    if (id !== "explore") {
        const expList = document.getElementById("explorerList");
        if (expList) expList.innerHTML = "";
    }
    if (id !== "compare") {
        const cmpList = document.getElementById("compareContent");
        if (cmpList) cmpList.innerHTML = "";
    }

    const presetsBar = document.getElementById("presetsBar");
    if (presetsBar) {
        presetsBar.style.display = (id === "landing" || id === "quiz") ? "flex" : "none";
    }

    document.querySelectorAll(".nav-btn").forEach(b => b.classList.remove("active"));
    if (id === "landing" || id === "quiz" || id === "results") {
        document.getElementById("navQuiz")?.classList.add("active");
    } else if (id === "explore") {
        document.getElementById("navExplorer")?.classList.add("active");
    } else if (id === "compare") {
        document.getElementById("navCompare")?.classList.add("active");
    }
}

function startQuiz() {
    showSection("quiz");
    showStep(1);
}

function openQuizNav() {
    showSection("quiz");
    showStep(1);
}

function loadCatalogCache() {
    try {
        const raw = sessionStorage.getItem(CATALOG_CACHE_KEY);
        if (!raw) return;
        const parsed = JSON.parse(raw);
        if (Array.isArray(parsed)) {
            allInstitutionsList = parsed;
            for (const item of parsed) {
                if (item && item.institution && item.institution.id) {
                    allInstitutionsCache[item.institution.id] = item;
                }
            }
        }
    } catch {
        // Ignore sessionStorage errors
    }
}

function saveCatalogCache(items) {
    if (!Array.isArray(items) || items.length === 0) return;
    allInstitutionsList = items;
    for (const item of items) {
        if (item && item.institution && item.institution.id) {
            allInstitutionsCache[item.institution.id] = item;
        }
    }
    try {
        sessionStorage.setItem(CATALOG_CACHE_KEY, JSON.stringify(items));
    } catch {
        // Ignore storage errors
    }
}

async function prefetchInstitutionsCatalog() {
    try {
        const resp = await fetch(`${API}/institutions`);
        if (!resp.ok) return;
        const data = await resp.json();
        saveCatalogCache(data.items || []);
    } catch {
        // Handled lazily if offline/failed
    }
}

function openExplorer() {
    if (allInstitutionsList.length > 0 && isExplorerDefaultFilters()) {
        const countEl = document.getElementById("explorerCount");
        if (countEl) countEl.textContent = `Найдено заведений: ${allInstitutionsList.length}`;
        renderInstitutionsList(
            document.getElementById("explorerList"),
            allInstitutionsList,
            "explorer-card-",
            false,
            "USD"
        );
        showSection("explore");
    } else {
        showSection("explore");
        fetchExplorerInstitutions();
    }
}

function isExplorerDefaultFilters() {
    return (
        !document.getElementById("explorerTrack").value &&
        !document.getElementById("explorerCountry").value &&
        (document.getElementById("explorerCurrency").value || "USD") === "USD" &&
        !document.getElementById("explorerMaxBudget").value.trim() &&
        !document.getElementById("explorerActivity").value &&
        !document.getElementById("explorerSearch").value.trim()
    );
}

function showValidation(msg) {
    const banner = document.getElementById("quizValidationMsg");
    if (!banner) return;
    if (!msg) {
        banner.style.display = "none";
        banner.textContent = "";
    } else {
        banner.textContent = msg;
        banner.style.display = "block";
    }
}

function showStep(step) {
    showValidation("");
    document.querySelectorAll(".quiz-step").forEach(s => s.classList.remove("active"));
    const el = document.getElementById("step" + step);
    if (el) el.classList.add("active");
    currentStep = step;
    updateProgress();

    const prevBtn = document.getElementById("quizPrevBtn");
    const nextBtn = document.getElementById("quizNextBtn");
    const submitBtn = document.getElementById("quizSubmitBtn");
    if (prevBtn) prevBtn.style.display = step > 1 ? "inline-flex" : "none";
    if (nextBtn) nextBtn.style.display = step < TOTAL_STEPS ? "inline-flex" : "none";
    if (submitBtn) submitBtn.style.display = step === TOTAL_STEPS ? "inline-flex" : "none";
}

function updateProgress() {
    const pct = Math.round((currentStep / TOTAL_STEPS) * 100);
    document.getElementById("progressFill").style.width = pct + "%";
    const progEl = document.getElementById("progressText");
    if (progEl) {
        if (currentLanguage === "en") progEl.textContent = `Step ${currentStep} of ${TOTAL_STEPS}`;
        else if (currentLanguage === "kz") progEl.textContent = `${currentStep} / ${TOTAL_STEPS} қадам`;
        else progEl.textContent = `Шаг ${currentStep} из ${TOTAL_STEPS}`;
    }
}

function nextStep() {
    if (currentStep === 1 && !gradeTrack) {
        showValidation("Выбери образовательный трек: после 9 или после 11 класса.");
        return;
    }
    if (currentStep === 4) {
        const raw = document.getElementById("budgetAmount").value.trim();
        const num = Number(raw);
        if (raw === "" || !Number.isFinite(num) || num < 0) {
            showValidation("Укажи корректный неотрицательный бюджет.");
            return;
        }
    }
    if (currentStep < TOTAL_STEPS) {
        showStep(currentStep + 1);
    }
}

function prevStep() {
    if (currentStep > 1) {
        showStep(currentStep - 1);
    }
}

// ===== Track selection =====
function selectTrack(track) {
    gradeTrack = track;
    showValidation("");
    document.querySelectorAll(".track-btn").forEach(b => {
        const active = b.dataset.track === track;
        b.classList.toggle("selected", active);
        b.setAttribute("aria-pressed", active ? "true" : "false");
    });
}

// ===== Init =====
async function loadQuizOptions() {
    loadShortlist();
    loadCatalogCache();
    try {
        const [optResp] = await Promise.all([
            fetch(API + "/quiz/options"),
            prefetchInstitutionsCatalog(),
        ]);
        quizOptions = await optResp.json();
        const badge = document.getElementById("freshnessBadge");
        badge.textContent = quizOptions.data_freshness || "builtin_fallback";
        badge.style.display = "inline-block";
    } catch (err) {
        console.error("Failed to load quiz options:", err);
        const badge = document.getElementById("freshnessBadge");
        if (badge) {
            badge.textContent = "builtin_fallback";
            badge.style.display = "inline-block";
        }
        return;
    }
    renderPresets();
    renderSubjects();
    renderActivities();
    renderCurrencies();
    renderCountries();
    renderLanguages();
    renderLifestyle();
    populateFilterSelects();
}

function renderPresets() {
    const list = document.getElementById("presetsList");
    if (!list || !quizOptions || !quizOptions.presets) return;
    list.innerHTML = "";
    const lang = currentLanguage || "ru";
    for (const preset of quizOptions.presets) {
        const tr = PRESET_TRANSLATIONS[preset.id]?.[lang];
        const pLabel = tr ? tr.label : preset.label;
        const pDesc = tr ? tr.desc : preset.description;

        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "preset-btn";
        btn.dataset.testid = preset.id;
        btn.textContent = pLabel;
        btn.title = pDesc;
        btn.onclick = () => applyPreset(preset);
        list.appendChild(btn);
    }
}

function applyPreset(preset) {
    const sub = preset.submission;
    resetQuizStateOnly();
    selectTrack(sub.grade_track);

    for (const r of sub.subject_ratings || []) {
        subjectRatings[r.subject_id] = { knowledge: r.knowledge, enjoyment: r.enjoyment };
        updateRatingButtonsDOM(r.subject_id, "knowledge", r.knowledge);
        updateRatingButtonsDOM(r.subject_id, "enjoyment", r.enjoyment);
    }

    selectedActivities = new Set(sub.preferred_activities || []);
    document.querySelectorAll("#activitiesGrid .activity-chip").forEach(chip => {
        const on = selectedActivities.has(chip.dataset.id);
        chip.classList.toggle("selected", on);
        chip.setAttribute("aria-pressed", on ? "true" : "false");
    });

    document.getElementById("budgetAmount").value = String(sub.budget_amount ?? 20000);
    document.getElementById("budgetPeriod").value = sub.budget_period || "annual";
    document.getElementById("budgetCurrency").value = sub.currency || "USD";

    selectedCountries = new Set((sub.preferred_countries || []).map(c => c.toUpperCase()));
    document.querySelectorAll("#countriesGrid .country-chip").forEach(chip => {
        const on = selectedCountries.has(chip.dataset.code);
        chip.classList.toggle("selected", on);
        chip.setAttribute("aria-pressed", on ? "true" : "false");
    });

    selectedLanguages = new Set(sub.preferred_languages || []);
    document.querySelectorAll("#languagesGrid .lang-chip").forEach(chip => {
        const on = selectedLanguages.has(chip.dataset.lang);
        chip.classList.toggle("selected", on);
        chip.setAttribute("aria-pressed", on ? "true" : "false");
    });

    selectedLifestyle = new Set(sub.lifestyle_tags || []);
    document.querySelectorAll("#lifestyleGrid .lifestyle-chip").forEach(chip => {
        const on = selectedLifestyle.has(chip.dataset.tag);
        chip.classList.toggle("selected", on);
        chip.setAttribute("aria-pressed", on ? "true" : "false");
    });

    document.getElementById("strictCountry").checked = Boolean(sub.strict_country_filter);

    showSection("quiz");
    showStep(1);
}

function renderSubjects() {
    const grid = document.getElementById("subjectsGrid");
    if (!grid || !quizOptions || !quizOptions.subjects) return;
    grid.innerHTML = "";
    const lang = currentLanguage || "ru";
    const kLabel = lang === "en" ? "Knowledge:" : (lang === "kz" ? "Білімі:" : "Знание:");
    const eLabel = lang === "en" ? "Enjoyment:" : (lang === "kz" ? "Ұнайды:" : "Нравится:");

    for (const subj of quizOptions.subjects) {
        const tr = SUBJECT_TRANSLATIONS[subj.id]?.[lang];
        const sName = tr ? tr.name : subj.name;
        const sDesc = tr ? tr.desc : subj.description;

        const card = document.createElement("div");
        card.className = "subject-card";
        card.dataset.testid = `subject-card-${subj.id}`;
        card.innerHTML = `
            <h4>${esc(sName)}</h4>
            <p class="subject-desc">${esc(sDesc)}</p>
            <div class="rating-row">
                <label>${kLabel}</label>
                <div class="rating-buttons" data-testid="subject-${esc(subj.id)}-knowledge" data-subject="${esc(subj.id)}" data-type="knowledge">
                    ${[1,2,3,4,5].map(n => `<button type="button" class="rating-btn" data-value="${n}" aria-pressed="false" onclick="setRating('${esc(subj.id)}','knowledge',${n},this)">${n}</button>`).join("")}
                </div>
            </div>
            <div class="rating-row">
                <label>${eLabel}</label>
                <div class="rating-buttons" data-testid="subject-${esc(subj.id)}-enjoyment" data-subject="${esc(subj.id)}" data-type="enjoyment">
                    ${[1,2,3,4,5].map(n => `<button type="button" class="rating-btn" data-value="${n}" aria-pressed="false" onclick="setRating('${esc(subj.id)}','enjoyment',${n},this)">${n}</button>`).join("")}
                </div>
            </div>
        `;
        grid.appendChild(card);

        if (subjectRatings[subj.id]) {
            if (subjectRatings[subj.id].knowledge) {
                updateRatingButtonsDOM(subj.id, "knowledge", subjectRatings[subj.id].knowledge);
            }
            if (subjectRatings[subj.id].enjoyment) {
                updateRatingButtonsDOM(subj.id, "enjoyment", subjectRatings[subj.id].enjoyment);
            }
        }
    }
}

function updateRatingButtonsDOM(subjectId, type, val) {
    const container = document.querySelector(`[data-testid="subject-${subjectId}-${type}"]`);
    if (!container) return;
    container.querySelectorAll(".rating-btn").forEach(b => {
        const on = Number(b.dataset.value) === Number(val);
        b.classList.toggle("selected", on);
        b.setAttribute("aria-pressed", on ? "true" : "false");
    });
}

function setRating(subjectId, type, val, btn) {
    if (!subjectRatings[subjectId]) {
        subjectRatings[subjectId] = { knowledge: 3, enjoyment: 3 };
    }
    subjectRatings[subjectId][type] = val;
    updateRatingButtonsDOM(subjectId, type, val);
}

function renderActivities() {
    const grid = document.getElementById("activitiesGrid");
    if (!grid || !quizOptions || !quizOptions.activities) return;
    grid.innerHTML = "";
    const lang = currentLanguage || "ru";
    for (const act of quizOptions.activities) {
        const trName = ACTIVITY_TRANSLATIONS[act.id]?.[lang] || act.name;
        const isSelected = selectedActivities.has(act.id);
        const chip = document.createElement("button");
        chip.type = "button";
        chip.className = "activity-chip" + (isSelected ? " selected" : "");
        chip.textContent = trName;
        chip.dataset.testid = `activity-${act.id}`;
        chip.dataset.id = act.id;
        chip.setAttribute("aria-pressed", isSelected ? "true" : "false");
        chip.onclick = () => {
            if (selectedActivities.has(act.id)) {
                selectedActivities.delete(act.id);
                chip.classList.remove("selected");
                chip.setAttribute("aria-pressed", "false");
            } else {
                selectedActivities.add(act.id);
                chip.classList.add("selected");
                chip.setAttribute("aria-pressed", "true");
            }
        };
        grid.appendChild(chip);
    }
}

function renderCurrencies() {
    const selects = [
        document.getElementById("budgetCurrency"),
        document.getElementById("resultsCurrency"),
        document.getElementById("explorerCurrency"),
    ];
    for (const sel of selects) {
        if (!sel) continue;
        sel.innerHTML = "";
        for (const c of quizOptions.currencies) {
            const opt = document.createElement("option");
            opt.value = c;
            opt.textContent = c;
            if (c === "USD") opt.selected = true;
            sel.appendChild(opt);
        }
    }
}

function renderCountries() {
    const grid = document.getElementById("countriesGrid");
    if (!grid || !quizOptions || !quizOptions.countries) return;
    grid.innerHTML = "";
    const lang = currentLanguage || "ru";
    for (const country of quizOptions.countries) {
        const trName = COUNTRY_TRANSLATIONS[country.cca2]?.[lang] || `${country.name} (${country.cca2})`;
        const isSelected = selectedCountries.has(country.cca2);
        const chip = document.createElement("button");
        chip.type = "button";
        chip.className = "country-chip" + (isSelected ? " selected" : "");
        chip.textContent = trName;
        chip.dataset.testid = `country-${country.cca2}`;
        chip.dataset.code = country.cca2;
        chip.setAttribute("aria-pressed", isSelected ? "true" : "false");
        chip.onclick = () => {
            if (selectedCountries.has(country.cca2)) {
                selectedCountries.delete(country.cca2);
                chip.classList.remove("selected");
                chip.setAttribute("aria-pressed", "false");
            } else {
                selectedCountries.add(country.cca2);
                chip.classList.add("selected");
                chip.setAttribute("aria-pressed", "true");
            }
        };
        grid.appendChild(chip);
    }
}

function renderLanguages() {
    const grid = document.getElementById("languagesGrid");
    if (!grid || !quizOptions) return;
    grid.innerHTML = "";
    const lang = currentLanguage || "ru";
    for (const lName of quizOptions.languages || ["English"]) {
        const trName = LANGUAGE_NAME_TRANSLATIONS[lName]?.[lang] || lName;
        const isSelected = selectedLanguages.has(lName);
        const chip = document.createElement("button");
        chip.type = "button";
        chip.className = "lang-chip" + (isSelected ? " selected" : "");
        chip.textContent = trName;
        chip.dataset.testid = `lang-${lName}`;
        chip.dataset.lang = lName;
        chip.setAttribute("aria-pressed", isSelected ? "true" : "false");
        chip.onclick = () => {
            if (selectedLanguages.has(lName)) {
                selectedLanguages.delete(lName);
                chip.classList.remove("selected");
                chip.setAttribute("aria-pressed", "false");
            } else {
                selectedLanguages.add(lName);
                chip.classList.add("selected");
                chip.setAttribute("aria-pressed", "true");
            }
        };
        grid.appendChild(chip);
    }
}

function renderLifestyle() {
    const grid = document.getElementById("lifestyleGrid");
    if (!grid || !quizOptions || !quizOptions.lifestyle_tags) return;
    grid.innerHTML = "";
    const lang = currentLanguage || "ru";
    for (const tag of quizOptions.lifestyle_tags) {
        const trText = LIFESTYLE_TRANSLATIONS[tag]?.[lang] || LIFESTYLE_LABELS[tag] || tag;
        const isSelected = selectedLifestyle.has(tag);
        const chip = document.createElement("button");
        chip.type = "button";
        chip.className = "lifestyle-chip" + (isSelected ? " selected" : "");
        chip.textContent = trText;
        chip.dataset.testid = `lifestyle-${tag}`;
        chip.dataset.tag = tag;
        chip.setAttribute("aria-pressed", isSelected ? "true" : "false");
        chip.onclick = () => {
            if (selectedLifestyle.has(tag)) {
                selectedLifestyle.delete(tag);
                chip.classList.remove("selected");
                chip.setAttribute("aria-pressed", "false");
            } else {
                selectedLifestyle.add(tag);
                chip.classList.add("selected");
                chip.setAttribute("aria-pressed", "true");
            }
        };
        grid.appendChild(chip);
    }
}

function populateFilterSelects() {
    const countrySel = document.getElementById("explorerCountry");
    const lang = currentLanguage || "ru";
    if (countrySel && quizOptions.countries) {
        const prevVal = countrySel.value;
        const allLabel = lang === "en" ? "All countries (All)" : (lang === "kz" ? "Барлық елдер (All)" : "Все страны (All)");
        countrySel.innerHTML = `<option value="">${allLabel}</option>`;
        for (const c of quizOptions.countries) {
            const trName = COUNTRY_TRANSLATIONS[c.cca2]?.[lang] || `${c.name} (${c.cca2})`;
            const opt = document.createElement("option");
            opt.value = c.cca2;
            opt.textContent = trName;
            countrySel.appendChild(opt);
        }
        if (prevVal) countrySel.value = prevVal;
    }

    const actSel = document.getElementById("explorerActivity");
    if (actSel && quizOptions.activities) {
        const prevVal = actSel.value;
        const allActLabel = lang === "en" ? "All activities (All)" : (lang === "kz" ? "Барлық белсенділіктер (All)" : "Все активности (All)");
        actSel.innerHTML = `<option value="">${allActLabel}</option>`;
        for (const a of quizOptions.activities) {
            const trAct = ACTIVITY_TRANSLATIONS[a.id]?.[lang] || a.name;
            const opt = document.createElement("option");
            opt.value = a.id;
            opt.textContent = trAct;
            actSel.appendChild(opt);
        }
        if (prevVal) actSel.value = prevVal;
    }
}

// ===== Submit Quiz =====
async function submitQuiz() {
    const submitBtn = document.getElementById("quizSubmitBtn");
    submitBtn.disabled = true;

    if (!gradeTrack) {
        showValidation("Выбери образовательный трек!");
        submitBtn.disabled = false;
        showStep(1);
        return;
    }

    const rawBudget = parseFloat(document.getElementById("budgetAmount").value);
    const budgetAmount = Number.isFinite(rawBudget) && rawBudget >= 0 ? rawBudget : 0;

    const subjectRatingsList = Object.entries(subjectRatings).map(([id, r]) => ({
        subject_id: id,
        knowledge: r.knowledge,
        enjoyment: r.enjoyment,
    }));

    const submission = {
        grade_track: gradeTrack,
        subject_ratings: subjectRatingsList,
        preferred_activities: Array.from(selectedActivities),
        budget_amount: budgetAmount,
        budget_period: document.getElementById("budgetPeriod").value,
        currency: document.getElementById("budgetCurrency").value,
        preferred_countries: Array.from(selectedCountries),
        preferred_languages: Array.from(selectedLanguages),
        lifestyle_tags: Array.from(selectedLifestyle),
        strict_country_filter: document.getElementById("strictCountry").checked,
        max_budget_filter_only: false,
    };

    lastSubmission = submission;
    showSection("loading");

    try {
        const resp = await fetch(API + "/recommendations", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(submission),
        });
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        const data = await resp.json();
        window._lastRecommendation = data;
        syncResultsControlsFromSubmission(submission);
        renderResults(data);
        showSection("results");
    } catch (err) {
        console.error("Recommendation failed:", err);
        showSection("quiz");
        showStep(5);
        showValidation("Ошибка при получении рекомендаций. Попробуй ещё раз.");
    } finally {
        submitBtn.disabled = false;
    }
}

function syncResultsControlsFromSubmission(sub) {
    const curSel = document.getElementById("resultsCurrency");
    const budgetInp = document.getElementById("resultsBudgetInput");
    const withinChk = document.getElementById("resultsWithinBudgetOnly");
    if (curSel) curSel.value = sub.currency || "USD";
    if (budgetInp) {
        const annualVal = sub.budget_period === "monthly" ? sub.budget_amount * 12 : sub.budget_amount;
        budgetInp.value = String(Math.round(annualVal));
    }
    if (withinChk) withinChk.checked = Boolean(sub.max_budget_filter_only);
}

async function applyResultsLiveFilters() {
    if (!lastSubmission) return;
    const cur = document.getElementById("resultsCurrency").value;
    const rawBudget = parseFloat(document.getElementById("resultsBudgetInput").value);
    const annualBudget = Number.isFinite(rawBudget) && rawBudget >= 0 ? rawBudget : 0;
    const withinOnly = document.getElementById("resultsWithinBudgetOnly").checked;

    const updated = {
        ...lastSubmission,
        currency: cur,
        budget_amount: annualBudget,
        budget_period: "annual",
        max_budget_filter_only: withinOnly,
    };
    lastSubmission = updated;

    try {
        const resp = await fetch(API + "/recommendations", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(updated),
        });
        if (!resp.ok) return;
        const data = await resp.json();
        window._lastRecommendation = data;
        renderResults(data);
    } catch (err) {
        console.error("Live filter update failed:", err);
    }
}

// ===== Render Results =====
function renderResults(data) {
    renderProfile(data.profile_summary);
    renderMajors(data.recommended_majors);
    renderInstitutionsList(
        document.getElementById("institutionsList"),
        data.recommended_institutions,
        "institution-card-",
        true,
        data.display_currency
    );
}

function renderProfile(profile) {
    const el = document.getElementById("profileSummary");
    const subjects = profile.dominant_quadrant_subjects || [];
    const clusters = profile.career_clusters || [];

    const quadrantLabels = {
        core_fit: "🎯 Ядро (знание + интерес)",
        growth_passion: "🌱 Рост (интерес, можно подтянуть)",
        capable_low_joy: "⚡ Умеешь, но не любишь",
        exploratory: "🔍 Разведка",
    };

    el.innerHTML = `
        <h4>Твой профиль</h4>
        <div class="card-tags">
            ${subjects.slice(0, 6).map(s => `<span class="tag">${esc(s.subject_name)}: ${esc(quadrantLabels[s.quadrant] || s.quadrant)}</span>`).join("")}
        </div>
        ${clusters.length ? `<p><strong>Карьерные кластеры:</strong> ${clusters.map(esc).join(", ")}</p>` : ""}
    `;
}

function renderMajors(majors) {
    const el = document.getElementById("majorsList");
    el.innerHTML = "";
    const lang = currentLanguage || "ru";

    for (const m of majors.slice(0, 10)) {
        const majorInfo = MAJOR_TRANSLATIONS[m.major.id]?.[lang];
        const mName = majorInfo ? majorInfo.name : m.major.name;
        const mDesc = majorInfo ? majorInfo.desc : m.major.description;
        const mCareers = majorInfo ? majorInfo.careers : m.major.career_outcomes.map(esc).join(", ");
        const mCluster = CLUSTER_TRANSLATIONS[m.major.field_cluster]?.[lang] || m.major.field_cluster;

        const card = document.createElement("div");
        card.className = "major-card";
        card.dataset.testid = `major-card-${m.major.id}`;
        card.innerHTML = `
            <div class="card-header">
                <h4>${esc(mName)}</h4>
                <span class="score-badge">${Math.round(m.score)}/100</span>
            </div>
            <div class="card-tags">
                <span class="tag">${esc(mCluster)}</span>
                ${m.major.grade_tracks.map(t => `<span class="tag">${t === "post-9th" ? "После 9 (post-9th)" : "После 11 (post-11th)"}</span>`).join("")}
            </div>
            <p style="font-size:0.9rem;color:var(--text-secondary);margin-bottom:8px">${esc(mDesc)}</p>
            ${m.match_reasons.length ? `<ul class="reasons-list">${m.match_reasons.map(r => `<li>${esc(translateReason(r, lang))}</li>`).join("")}</ul>` : ""}
            ${m.caution_notes.length ? `<ul class="caution-list">${m.caution_notes.map(c => `<li>${esc(translateCaution(c, lang))}</li>`).join("")}</ul>` : ""}
            <p style="font-size:0.85rem;color:var(--text-secondary)"><strong>${lang === "en" ? "Careers:" : (lang === "kz" ? "Мансап:" : "Карьера:")}</strong> ${esc(mCareers)}</p>
        `;
        el.appendChild(card);
    }
}

function renderCostTableHTML(costSummary) {
    const d = costSummary.display;
    const lang = currentLanguage || "ru";
    const cur = d.currency;

    let computedAnnualTotal = 0;
    const rowsHTML = Object.entries(COST_LABELS).map(([key, label]) => {
        const isEnabled = enabledCostCategories.has(key);
        const val = d[key] || 0;
        if (isEnabled) {
            computedAnnualTotal += val;
        }
        const monthlyVal = Math.round((val / 12) * 100) / 100;
        const rowClass = isEnabled ? "" : "cost-disabled";
        const desc = COST_DESCRIPTIONS[key]?.[lang] || "";
        const badge = isEnabled ? "" : `<span class="cost-disabled-badge">${lang === "en" ? "Excluded" : "Убрано"}</span>`;

        return `
            <tr class="${rowClass}">
                <td>
                    ${esc(label)}${badge}
                    ${desc ? `<span class="info-bubble" title="${esc(desc)}" tabindex="0"> ℹ️</span>` : ""}
                </td>
                <td>${isEnabled ? esc(fmt(val, cur)) : `<span style="text-decoration:line-through;opacity:0.5">${esc(fmt(val, cur))}</span> $0.00`}</td>
                <td>${isEnabled ? esc(fmt(monthlyVal, cur)) : `<span style="text-decoration:line-through;opacity:0.5">${esc(fmt(monthlyVal, cur))}</span> $0.00`}</td>
            </tr>
        `;
    }).join("");

    const computedMonthlyTotal = Math.round((computedAnnualTotal / 12) * 100) / 100;

    return `
        <table>
            <tr><th>Категория</th><th>В год / Annual (${esc(cur)})</th><th>В месяц / Monthly</th></tr>
            ${rowsHTML}
            <tr class="total-row"><td>Итого (Total)</td><td>${esc(fmt(computedAnnualTotal, cur))}</td><td>${esc(fmt(computedMonthlyTotal, cur))}</td></tr>
        </table>
    `;
}

function renderInstitutionsList(container, items, cardPrefix, isMatchWrapper, currencyOverride) {
    container.innerHTML = "";
    if (!items || items.length === 0) {
        container.innerHTML = '<div class="empty-state">Ничего не найдено (No matching institutions found). Попробуйте изменить фильтры или сбросить (Reset).</div>';
        return;
    }

    const lang = currentLanguage || "ru";
    const activeShortlist = new Set(shortlistIds);
    for (const item of items) {
        const i = item.institution;
        const c = item.country;
        const cs = item.cost_summary;
        const bf = BUDGET_FIT_LABELS[cs.budget_fit] || { text: cs.budget_fit, cls: "" };
        allInstitutionsCache[i.id] = { institution: i, country: c, cost_summary: cs };

        const isBookmarked = activeShortlist.has(i.id);
        const activeCur = currencyOverride || cs.display.currency;
        const cTrName = COUNTRY_TRANSLATIONS[c.cca2]?.[lang] || `${c.name} (${c.cca2})`;

        const card = document.createElement("div");
        card.className = "institution-card";
        card.dataset.testid = `${cardPrefix}${i.id}`;
        card.innerHTML = `
            <div class="card-header">
                <div>
                    <h4>${esc(i.name)}</h4>
                    <p style="font-size:0.9rem;color:var(--text-secondary)">${esc(i.city)}, ${esc(cTrName)} · ${esc(i.pathway_type)} · ${esc(i.duration_years)} г. · ${esc(i.credential)}</p>
                </div>
                ${isMatchWrapper ? `<span class="score-badge">${Math.round(item.score)}/100</span>` : `<span class="tag">${esc(c.cca2)}</span>`}
            </div>
            <div class="card-tags">
                <span class="tag ${esc(bf.cls)}">${esc(bf.text)}</span>
                <span class="tag">${i.grade_track === "post-9th" ? "После 9 (post-9th)" : "После 11 (post-11th)"}</span>
                ${i.instruction_languages.map(l => `<span class="tag">${esc(LANGUAGE_NAME_TRANSLATIONS[l]?.[lang] || l)}</span>`).join("")}
            </div>
            <p style="font-size:0.88rem;color:var(--text-secondary);margin-bottom:8px">${esc(i.summary)}</p>

            ${isMatchWrapper && item.match_reasons?.length ? `<ul class="reasons-list">${item.match_reasons.map(r => `<li>${esc(translateReason(r, lang))}</li>`).join("")}</ul>` : ""}
            ${isMatchWrapper && item.caution_notes?.length ? `<ul class="caution-list">${item.caution_notes.map(cn => `<li>${esc(translateCaution(cn, lang))}</li>`).join("")}</ul>` : ""}

            <div data-testid="cost-breakdown-${esc(i.id)}" class="cost-breakdown">
                ${renderCostTableHTML(cs)}
            </div>

            ${isMatchWrapper && item.top_majors?.length ? `
                <div style="margin-top:10px">
                    <strong>Топ специальности:</strong>
                    <div class="card-tags" style="margin-top:4px">
                        ${item.top_majors.map(m => `<span class="tag">${esc(MAJOR_TRANSLATIONS[m.major.id]?.[lang]?.name || m.major.name)} (${Math.round(m.score)})</span>`).join("")}
                    </div>
                </div>
            ` : ""}

            <div class="card-actions">
                <button type="button" data-testid="detail-btn-${esc(i.id)}" class="btn btn-secondary btn-sm" onclick="openDetailModal('${esc(i.id)}', '${esc(activeCur)}')">Подробнее (Details)</button>
                <button type="button" data-testid="shortlist-toggle-${esc(i.id)}" data-inst-id="${esc(i.id)}" class="btn btn-outline btn-sm ${isBookmarked ? "active" : ""}" aria-pressed="${isBookmarked ? "true" : "false"}" onclick="toggleShortlist('${esc(i.id)}')">${isBookmarked ? "★ В сравнении" : "☆ Сравнить"}</button>
            </div>
        `;
        container.appendChild(card);
    }
}

// ===== Explorer =====
async function fetchExplorerInstitutions() {
    if (explorerAbort) explorerAbort.abort();
    explorerAbort = new AbortController();

    const params = new URLSearchParams();
    const track = document.getElementById("explorerTrack").value;
    const country = document.getElementById("explorerCountry").value;
    const currency = document.getElementById("explorerCurrency").value || "USD";
    const maxBudget = document.getElementById("explorerMaxBudget").value.trim();
    const activity = document.getElementById("explorerActivity").value;
    const q = document.getElementById("explorerSearch").value.trim();

    explorerCurrency = currency;

    if (track) params.set("grade_track", track);
    if (country) params.set("country", country);
    params.set("currency", currency);
    if (maxBudget !== "" && Number.isFinite(Number(maxBudget)) && Number(maxBudget) >= 0) {
        params.set("max_budget", maxBudget);
    }
    if (activity) params.set("activity", activity);
    if (q) params.set("q", q);

    try {
        const resp = await fetch(`${API}/institutions?${params.toString()}`, {
            signal: explorerAbort.signal,
        });
        if (!resp.ok) return;
        const data = await resp.json();
        if (isExplorerDefaultFilters()) {
            saveCatalogCache(data.items || []);
        }
        const countEl = document.getElementById("explorerCount");
        if (countEl) countEl.textContent = `Найдено заведений: ${data.total}`;
        renderInstitutionsList(
            document.getElementById("explorerList"),
            data.items,
            "explorer-card-",
            false,
            currency
        );
    } catch (err) {
        if (err.name !== "AbortError") {
            console.error("Explorer fetch error:", err);
        }
    }
}

function scheduleExplorerFetch(immediate = false) {
    if (explorerDebounce) clearTimeout(explorerDebounce);
    if (immediate) {
        fetchExplorerInstitutions();
    } else {
        explorerDebounce = setTimeout(fetchExplorerInstitutions, 60);
    }
}

function resetExplorerFilters() {
    document.getElementById("explorerSearch").value = "";
    document.getElementById("explorerTrack").value = "";
    document.getElementById("explorerCountry").value = "";
    document.getElementById("explorerCurrency").value = "USD";
    document.getElementById("explorerMaxBudget").value = "";
    document.getElementById("explorerActivity").value = "";
    fetchExplorerInstitutions();
}

// ===== Compare View =====
function openCompare() {
    const missing = shortlistIds.some(id => !allInstitutionsCache[id]);
    if (!missing) {
        renderCompareSync();
        showSection("compare");
    } else {
        fetchCompareAndRender().then(() => showSection("compare"));
    }
}

async function fetchCompareAndRender() {
    if (shortlistIds.length > 0) {
        try {
            const resp = await fetch(`${API}/institutions`);
            if (resp.ok) {
                const data = await resp.json();
                saveCatalogCache(data.items || []);
            }
        } catch (err) {
            console.error("Failed to load institutions for compare:", err);
        }
    }
    renderCompareSync();
}

function renderCompare() {
    renderCompareSync();
}

function renderCompareSync() {
    const container = document.getElementById("compareContent");
    if (!container) return;

    if (shortlistIds.length === 0) {
        container.innerHTML = '<div class="empty-state">Список сравнения пуст (Shortlist is empty). Отметьте учебные заведения в результатах или каталоге.</div>';
        return;
    }

    const validItems = shortlistIds.map(id => allInstitutionsCache[id]).filter(Boolean);
    if (validItems.length === 0) {
        container.innerHTML = '<div class="empty-state">Выбранные учебные заведения не найдены в каталоге.</div>';
        return;
    }

    container.innerHTML = "";
    for (const item of validItems) {
        const i = item.institution;
        const c = item.country;
        const cs = item.cost_summary;
        const card = document.createElement("div");
        card.className = "compare-card";
        card.dataset.testid = `compare-card-${i.id}`;
        card.innerHTML = `
            <div class="card-header">
                <div>
                    <h4>${esc(i.name)}</h4>
                    <p style="font-size:0.85rem;color:var(--text-secondary)">${esc(i.city)}, ${esc(c.name)} (${esc(c.cca2)})</p>
                </div>
                <span class="tag">${esc(i.grade_track)}</span>
            </div>
            <p style="font-size:0.85rem;margin-bottom:8px"><strong>Формат:</strong> ${esc(i.pathway_type)} · ${esc(i.duration_years)} г. · ${esc(i.credential)}</p>
            <div class="cost-breakdown">${renderCostTableHTML(cs)}</div>
            <p style="font-size:0.82rem;color:var(--text-secondary);margin-top:8px"><strong>Стипендии:</strong> ${esc(cs.scholarship_note)}</p>
            <p style="font-size:0.82rem;color:var(--text-secondary);margin-top:4px"><strong>Подработка:</strong> ${esc(cs.part_time_work_note)}</p>
            <div class="card-actions">
                <button type="button" data-testid="detail-btn-${esc(i.id)}" class="btn btn-secondary btn-sm" onclick="openDetailModal('${esc(i.id)}', '${esc(cs.display.currency)}')">Подробнее</button>
                <button type="button" data-testid="shortlist-toggle-${esc(i.id)}" data-inst-id="${esc(i.id)}" class="btn btn-outline btn-sm active" aria-pressed="true" onclick="toggleShortlist('${esc(i.id)}')">Убрать</button>
            </div>
        `;
        container.appendChild(card);
    }
}

// ===== Formatting =====
function fmt(num, currency) {
    try {
        return new Intl.NumberFormat("en-US", {
            style: "currency",
            currency: currency,
            maximumFractionDigits: 2,
        }).format(num) + ` (${currency})`;
    } catch {
        return `${num} ${currency}`;
    }
}

// ===== Detail Modal =====
async function openDetailModal(institutionId, currency) {
    const modal = document.getElementById("detailModal");
    const body = document.getElementById("detailModalBody");

    const activeCurrency = currency || explorerCurrency || "USD";
    const params = new URLSearchParams({ currency: activeCurrency });
    try {
        const resp = await fetch(`${API}/institutions/${encodeURIComponent(institutionId)}?${params.toString()}`);
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        const data = await resp.json();
        renderDetailModal(data, body);
        modal.style.display = "flex";
    } catch (err) {
        body.innerHTML = `<p>Ошибка загрузки: ${esc(err.message)}</p>`;
        modal.style.display = "flex";
    }
}

function renderDetailModal(data, body) {
    const lang = currentLanguage || "ru";
    const i = data.institution;
    const c = data.country;
    const cs = data.cost_summary;
    const d = cs.display;
    const sched = i.schedule;
    const cTrName = COUNTRY_TRANSLATIONS[c.cca2]?.[lang] || `${c.name} (${c.cca2})`;

    body.innerHTML = `
        <h2>${esc(i.name)}</h2>
        <p style="color:var(--text-secondary);margin-bottom:8px">${esc(i.city)}, ${esc(cTrName)} · ${esc(i.pathway_type)} · ${esc(i.duration_years)} г. · ${esc(i.credential)}</p>
        <p>${esc(i.summary)}</p>

        <div data-testid="detail-cost-section" class="modal-section">
            <h3>💰 Расходы в год и месяц — Annual & Monthly Costs (${esc(d.currency)})</h3>
            ${renderCostTableHTML(cs)}
            <p style="font-size:0.85rem;margin-top:8px">🎓 <strong>Стипендии (Scholarships):</strong> ${esc(cs.scholarship_note)}</p>
            <p style="font-size:0.85rem">💼 <strong>Подработка (Part-time work):</strong> ${esc(cs.part_time_work_note)}</p>
        </div>

        <div data-testid="detail-schedule-section" class="modal-section">
            <h3>📅 Как устроено, что нужно и во сколько (Schedule & Requirements)</h3>
            <p><strong>Поступление (Admissions):</strong> ${esc(sched.how_it_works.admissions_process)}</p>
            <p><strong>Система обучения:</strong> ${esc(sched.how_it_works.credit_and_study_system)}</p>
            <p><strong>Посещение и оценки:</strong> ${esc(sched.how_it_works.attendance_and_grading)}</p>
            <p><strong>Академические требования (Prerequisites):</strong> ${esc(sched.what_is_required.academic_prerequisites)}</p>
            <p><strong>Экзамены:</strong> ${esc(sched.what_is_required.standardized_exams)}</p>
            <p><strong>Языковые требования (Language):</strong> ${esc(sched.what_is_required.language_requirement)}</p>
            <p><strong>Портфолио / интервью:</strong> ${esc(sched.what_is_required.portfolio_or_interview)}</p>
            <p><strong>Возраст и опекунство (Age / Guardian rule):</strong> ${esc(sched.what_is_required.age_and_guardian_rule)}</p>
            <p><strong>Учебный календарь (Academic calendar):</strong> ${esc(sched.when_it_takes_place.academic_calendar)}</p>
            <p><strong>Занятия (Class hours):</strong> ${esc(sched.when_it_takes_place.typical_class_hours)}</p>
            <p><strong>Распорядок дня (Daily schedule):</strong></p>
            <ul style="padding-left:20px;margin:4px 0">${sched.when_it_takes_place.daily_schedule.map(b => `<li>${esc(b.time_window)}: ${esc(b.activity)}</li>`).join("")}</ul>
            <p><strong>График поступления (Timeline):</strong></p>
            <ul style="padding-left:20px;margin:4px 0">${sched.when_it_takes_place.admissions_timeline.map(m => `<li>${esc(m.window)}: ${esc(m.milestone)}</li>`).join("")}</ul>
            <p><strong>Виза (Visa lead time):</strong> ${esc(sched.when_it_takes_place.visa_lead_time)}</p>
        </div>

        <div data-testid="detail-country-section" class="modal-section">
            <h3>🌍 Страна: ${esc(cTrName)}</h3>
            <p><strong>Регион и столица:</strong> ${esc(c.region)}, ${esc(c.capital)}</p>
            <p><strong>Языки:</strong> ${c.languages.map(l => esc(LANGUAGE_NAME_TRANSLATIONS[l]?.[lang] || l)).join(", ")}</p>
            <p><strong>Виза (Visa):</strong> ${esc(c.visa_summary)}</p>
            <p><strong>Несовершеннолетним (Minor / Guardian rules):</strong> ${esc(c.post_9th_minor_rules)}</p>
            <p><strong>Право на работу (Work rights):</strong> ${esc(c.work_rights)}</p>
            <p><strong>Жильё (Housing):</strong> ${esc(c.housing_norms)}</p>
            <p><strong>Медицина (Healthcare):</strong> ${esc(c.healthcare_norms)}</p>
            <p><strong>Безопасность и культура:</strong> ${esc(c.safety_and_culture)}</p>
        </div>

        <div class="modal-section">
            <h3>📚 Специальности</h3>
            <div class="card-tags">
                ${data.majors.map(m => `<span class="tag">${esc(MAJOR_TRANSLATIONS[m.id]?.[lang]?.name || m.name)}</span>`).join("")}
            </div>
        </div>

        <p style="margin-top:16px">🌐 <a href="${esc(i.official_url)}" target="_blank" rel="noopener">${esc(i.official_url)}</a></p>
    `;
}

function closeDetailModal() {
    document.getElementById("detailModal").style.display = "none";
}

// ===== Reset =====
function resetQuizStateOnly() {
    subjectRatings = {};
    selectedActivities = new Set();
    selectedCountries = new Set();
    selectedLanguages = new Set();
    selectedLifestyle = new Set();
    gradeTrack = null;
    document.getElementById("strictCountry").checked = false;
    document.querySelectorAll(".rating-btn").forEach(b => {
        b.classList.remove("selected");
        b.setAttribute("aria-pressed", "false");
    });
    document.querySelectorAll(".activity-chip, .country-chip, .lifestyle-chip, .lang-chip, .track-btn").forEach(c => {
        c.classList.remove("selected");
        c.setAttribute("aria-pressed", "false");
    });
}

function resetQuiz() {
    resetQuizStateOnly();
    showSection("landing");
}

// ===== Boot & Event Wiring =====
document.addEventListener("DOMContentLoaded", () => {
    setLanguage(currentLanguage);
    loadQuizOptions();

    document.addEventListener("keydown", e => {
        if (e.key === "Escape") closeDetailModal();
    });

    // Results live filters
    document.getElementById("resultsCurrency")?.addEventListener("change", applyResultsLiveFilters);
    document.getElementById("resultsBudgetInput")?.addEventListener("change", applyResultsLiveFilters);
    document.getElementById("resultsBudgetInput")?.addEventListener("input", applyResultsLiveFilters);
    document.getElementById("resultsWithinBudgetOnly")?.addEventListener("change", applyResultsLiveFilters);

    // Explorer live filters
    document.getElementById("explorerTrack")?.addEventListener("change", () => scheduleExplorerFetch(true));
    document.getElementById("explorerCountry")?.addEventListener("change", () => scheduleExplorerFetch(true));
    document.getElementById("explorerCurrency")?.addEventListener("change", () => scheduleExplorerFetch(true));
    document.getElementById("explorerActivity")?.addEventListener("change", () => scheduleExplorerFetch(true));
    document.getElementById("explorerMaxBudget")?.addEventListener("input", () => scheduleExplorerFetch(false));
    document.getElementById("explorerSearch")?.addEventListener("input", () => scheduleExplorerFetch(false));
});
