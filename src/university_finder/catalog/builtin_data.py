"""Authoritative built-in global catalog for post-9th and post-11th pathways."""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType

from university_finder.domain.budget import build_cost_breakdown
from university_finder.domain.models import (
    ActivityId,
    ActivityInfo,
    AdmissionsMilestone,
    BudgetPeriod,
    CostBreakdown5,
    CountryProfile,
    CurrencyCode,
    DailyScheduleBlock,
    GradeTrack,
    Institution,
    LifestyleTag,
    MajorProgram,
    QuizPreset,
    QuizSubmission,
    ScheduleDetails,
    ScheduleHowItWorks,
    ScheduleWhatIsRequired,
    ScheduleWhenItTakesPlace,
    SubjectId,
    SubjectInfo,
    SubjectRating,
)


def _usd_cost(
    tuition_fees: float,
    travel_commute: float,
    food: float,
    entertainment: float,
    activities: float,
) -> CostBreakdown5:
    return build_cost_breakdown(
        tuition_fees=tuition_fees,
        travel_commute=travel_commute,
        food=food,
        entertainment=entertainment,
        activities=activities,
        currency=CurrencyCode.USD,
    )


def _sched(
    *,
    admissions_process: str,
    credit_and_study_system: str,
    attendance_and_grading: str,
    academic_prerequisites: str,
    standardized_exams: str,
    language_requirement: str,
    portfolio_or_interview: str,
    age_and_guardian_rule: str,
    academic_calendar: str,
    typical_class_hours: str,
    daily_blocks: list[tuple[str, str]],
    milestones: list[tuple[str, str]],
    visa_lead_time: str,
) -> ScheduleDetails:
    return ScheduleDetails(
        how_it_works=ScheduleHowItWorks(
            admissions_process=admissions_process,
            credit_and_study_system=credit_and_study_system,
            attendance_and_grading=attendance_and_grading,
        ),
        what_is_required=ScheduleWhatIsRequired(
            academic_prerequisites=academic_prerequisites,
            standardized_exams=standardized_exams,
            language_requirement=language_requirement,
            portfolio_or_interview=portfolio_or_interview,
            age_and_guardian_rule=age_and_guardian_rule,
        ),
        when_it_takes_place=ScheduleWhenItTakesPlace(
            academic_calendar=academic_calendar,
            typical_class_hours=typical_class_hours,
            daily_schedule=[
                DailyScheduleBlock(time_window=win, activity=act)
                for win, act in daily_blocks
            ],
            admissions_timeline=[
                AdmissionsMilestone(window=win, milestone=ms)
                for win, ms in milestones
            ],
            visa_lead_time=visa_lead_time,
        ),
    )


COUNTRIES: tuple[CountryProfile, ...] = (
    CountryProfile(
        cca2="US",
        cca3="USA",
        worldbank_iso3="USA",
        name="United States",
        region="North America",
        capital="Washington, D.C.",
        currency=CurrencyCode.USD,
        languages=["English"],
        instruction_languages=["English"],
        climate_tags=["four-seasons", "sunny-southwest"],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.CAMPUS_TOWN,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.TECH_HUB,
        ],
        visa_summary="F-1 Student Visa via school-issued Form I-20 and SEVIS I-901 fee.",
        post_9th_minor_rules=(
            "Minors aged 14-17 require parental consent, a designated US emergency guardian, "
            "and supervised residential dormitories in early-college programs."
        ),
        work_rights=(
            "Up to 20 hours/week on-campus work under F-1; CPT/OPT internships after Year 1."
        ),
        healthcare_norms="Mandatory university health insurance plan (~$1,800-$3,200/yr).",
        housing_norms=(
            "On-campus residential dorms standard in Years 1-2; housing cost is separate "
            "from the 5-category tuition/living baseline."
        ),
        safety_and_culture=(
            "24/7 campus security, active residential clubs, and flexible interdisciplinary "
            "credit pathways."
        ),
    ),
    CountryProfile(
        cca2="GB",
        cca3="GBR",
        worldbank_iso3="GBR",
        name="United Kingdom",
        region="Europe",
        capital="London",
        currency=CurrencyCode.GBP,
        languages=["English"],
        instruction_languages=["English"],
        climate_tags=["mild-maritime", "cool-rainy"],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        visa_summary="Child Student Visa (ages 4-17) or Student Route (16+) via CAS letter.",
        post_9th_minor_rules=(
            "Under-18 students require a UK-registered private guardian and approved "
            "boarding hall or vetted homestay arrangement."
        ),
        work_rights="10 hrs/week in FE/Foundation colleges (16+); 20 hrs/week at degree level.",
        healthcare_norms="Immigration Health Surcharge (IHS ~GBP 776/yr) grants NHS access.",
        housing_norms=(
            "University halls of residence or vetted homestay housing for under-18 entrants."
        ),
        safety_and_culture=(
            "Pedestrian-friendly campuses, active student unions, and early subject "
            "specialization."
        ),
    ),
    CountryProfile(
        cca2="DE",
        cca3="DEU",
        worldbank_iso3="DEU",
        name="Germany",
        region="Europe",
        capital="Berlin",
        currency=CurrencyCode.EUR,
        languages=["German"],
        instruction_languages=["German", "English"],
        climate_tags=["four-seasons", "temperate"],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.TECH_HUB,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        visa_summary="National D Visa + residence permit with blocked account (~EUR 11,904/yr).",
        post_9th_minor_rules=(
            "Under-18 FOS entrants require notarized parental consent, a German legal "
            "guardian, and youth residence or vetted host accommodation."
        ),
        work_rights="140 full days or 280 half days/year (max 20 hrs/week during term).",
        healthcare_norms="Statutory student health insurance (TK/AOK ~EUR 130/month).",
        housing_norms=(
            "Subsidized Studierendenwerk dormitories (EUR 300-550/mo) and shared WG flats."
        ),
        safety_and_culture=(
            "High public safety, punctual U-Bahn/rail transit, and near-zero public tuition."
        ),
    ),
    CountryProfile(
        cca2="CA",
        cca3="CAN",
        worldbank_iso3="CAN",
        name="Canada",
        region="North America",
        capital="Ottawa",
        currency=CurrencyCode.CAD,
        languages=["English", "French"],
        instruction_languages=["English", "French"],
        climate_tags=["four-seasons", "snowy-winters"],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.CAMPUS_TOWN,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
            LifestyleTag.TECH_HUB,
        ],
        visa_summary="Canadian Study Permit + Provincial Attestation Letter (+ Quebec CAQ).",
        post_9th_minor_rules=(
            "Minors under 17/18 require a notarized IMM 5646 Canadian Custodianship "
            "Declaration and approved dorm or homestay."
        ),
        work_rights=(
            "Up to 24 hrs/week off-campus during term and full-time during scheduled breaks."
        ),
        healthcare_norms=(
            "Provincial health coverage or institutional UHIP/Guard.me "
            "medical insurance (~CAD 750/yr)."
        ),
        housing_norms="Campus residences or vetted CEGEP homestays near transit corridors.",
        safety_and_culture=(
            "Welcoming multicultural cities, structured Co-Op terms, and post-study PGWP paths."
        ),
    ),
    CountryProfile(
        cca2="JP",
        cca3="JPN",
        worldbank_iso3="JPN",
        name="Japan",
        region="East Asia",
        capital="Tokyo",
        currency=CurrencyCode.JPY,
        languages=["Japanese"],
        instruction_languages=["Japanese", "English"],
        climate_tags=["four-seasons", "mild-coastal"],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.TECH_HUB,
        ],
        visa_summary="Certificate of Eligibility (CoE) followed by Japanese Student Visa.",
        post_9th_minor_rules=(
            "Kosen entrants aged 15+ reside in supervised campus dormitories for Years 1-2 "
            "with institutional guardianship."
        ),
        work_rights="Up to 28 hrs/week with immigration work permission (8 hrs/day on breaks).",
        healthcare_norms="National Health Insurance (NHI ~JPY 20,000/yr covering 70% of care).",
        housing_norms="Subsidized Kosen/university dormitories with easy rail commutes.",
        safety_and_culture=(
            "Ultra-low crime, punctual commuter rail, and structured bukatsu club life."
        ),
    ),
    CountryProfile(
        cca2="NL",
        cca3="NLD",
        worldbank_iso3="NLD",
        name="Netherlands",
        region="Europe",
        capital="Amsterdam",
        currency=CurrencyCode.EUR,
        languages=["Dutch"],
        instruction_languages=["English", "Dutch"],
        climate_tags=["mild-maritime", "windy-temperate"],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.CAMPUS_TOWN,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.TECH_HUB,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        visa_summary="Institution-sponsored MVV entry visa and IND study residence permit.",
        post_9th_minor_rules=(
            "Under-18 MBO/university entrants need parental consent, a Dutch emergency "
            "contact, and verified youth student housing."
        ),
        work_rights="EU students work freely; non-EU students 16 hrs/week with a TWV permit.",
        healthcare_norms="International student policy (~EUR 600/yr) or Dutch basic insurance.",
        housing_norms="Reserve DUWO/SSH student rooms 4-6 months early; bike-first transit.",
        safety_and_culture=(
            "Egalitarian classrooms, widespread English fluency, and project-based learning."
        ),
    ),
    CountryProfile(
        cca2="AU",
        cca3="AUS",
        worldbank_iso3="AUS",
        name="Australia",
        region="Oceania",
        capital="Canberra",
        currency=CurrencyCode.AUD,
        languages=["English"],
        instruction_languages=["English"],
        climate_tags=["mild-coastal", "warm-sunny"],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        visa_summary="Student Visa (Subclass 500) via Confirmation of Enrolment (CoE).",
        post_9th_minor_rules=(
            "Under-18 students require a mandatory CAAW welfare letter from the institution "
            "and approved homestay or residential college."
        ),
        work_rights="48 hrs/fortnight during semester and unlimited hours during study breaks.",
        healthcare_norms="Mandatory Overseas Student Health Cover (OSHC ~AUD 650/yr).",
        housing_norms="Approved under-18 homestays, residential dorms, or shared rental housing.",
        safety_and_culture=(
            "Outdoor coastal lifestyle, high part-time wages, and clear TAFE-to-degree ladders."
        ),
    ),
    CountryProfile(
        cca2="SG",
        cca3="SGP",
        worldbank_iso3="SGP",
        name="Singapore",
        region="Southeast Asia",
        capital="Singapore",
        currency=CurrencyCode.SGD,
        languages=["English", "Mandarin", "Malay", "Tamil"],
        instruction_languages=["English"],
        climate_tags=["tropical-warm", "year-round-summer"],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.TECH_HUB,
        ],
        visa_summary=(
            "ICA SOLAR Student's Pass visa sponsored directly by the admitting institution."
        ),
        post_9th_minor_rules=(
            "Under-18 Polytechnic/PFP entrants require a local adult sponsor/guardian and "
            "approved student hostel accommodation."
        ),
        work_rights=(
            "Up to 16 hours/week part-time work during term at approved "
            "Polytechnics and Universities."
        ),
        healthcare_norms="Compulsory institutional outpatient and hospitalization insurance.",
        housing_norms="Campus halls or student hostels connected to concessional MRT transit.",
        safety_and_culture=(
            "Ultra-safe garden city with English instruction and strong ASEAN STEM demand."
        ),
    ),
    CountryProfile(
        cca2="KR",
        cca3="KOR",
        worldbank_iso3="KOR",
        name="South Korea",
        region="East Asia",
        capital="Seoul",
        currency=CurrencyCode.KRW,
        languages=["Korean"],
        instruction_languages=["Korean", "English"],
        climate_tags=["four-seasons", "crisp-autumn"],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.CAMPUS_TOWN,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.TECH_HUB,
        ],
        visa_summary=(
            "D-2 (degree) or D-4 (language/pre-college) visa via Certificate of Admission."
        ),
        post_9th_minor_rules=(
            "Under-18 Meister entrants require notarized parental consent and live in "
            "supervised campus dormitories with housemasters."
        ),
        work_rights=(
            "20-25 hours/week part-time work depending on GPA and TOPIK level "
            "after immigration approval."
        ),
        healthcare_norms="Automatic National Health Insurance Service (NHIS ~KRW 75,000/mo).",
        housing_norms="Affordable campus dormitories with meal plans and KTX/metro access.",
        safety_and_culture=(
            "24/7 safe campuses, ultra-fast broadband, and deep hardware/software ecosystems."
        ),
    ),
    CountryProfile(
        cca2="FR",
        cca3="FRA",
        worldbank_iso3="FRA",
        name="France",
        region="Europe",
        capital="Paris",
        currency=CurrencyCode.EUR,
        languages=["French"],
        instruction_languages=["French", "English"],
        climate_tags=["temperate", "mediterranean-south"],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        visa_summary="VLS-TS Etudiant long-stay student visa processed via Campus France.",
        post_9th_minor_rules=(
            "Under-18 Lycee entrants require a French adult garant, parental authorization, "
            "and supervised internat boarding or vetted host family."
        ),
        work_rights="Up to 964 hrs/year (~18-20 hrs/week) plus paid curriculum internships.",
        healthcare_norms=(
            "Free French Social Security (Ameli) health insurance coverage "
            "plus optional mutuelle."
        ),
        housing_norms="CROUS student residences and CAF housing subsidies where eligible.",
        safety_and_culture=(
            "Low public fees, vibrant culinary and civic culture, and structured paid stages."
        ),
    ),
    CountryProfile(
        cca2="CH",
        cca3="CHE",
        worldbank_iso3="CHE",
        name="Switzerland",
        region="Europe",
        capital="Bern",
        currency=CurrencyCode.CHF,
        languages=["German", "French", "Italian"],
        instruction_languages=["German", "English", "French"],
        climate_tags=["four-seasons", "alpine"],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.CAMPUS_TOWN,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.TECH_HUB,
        ],
        visa_summary="National D Visa and Cantonal B Permit (~CHF 21,000/yr financial proof).",
        post_9th_minor_rules=(
            "Minors aged 15-17 in Swiss hospitality/VET academies reside in supervised "
            "campus boarding under institutional guardianship."
        ),
        work_rights=(
            "15 hours/week part-time work after 6 months of residence, "
            "or paid VET internship terms."
        ),
        healthcare_norms=(
            "Mandatory LAMal health insurance or approved student exemption (~CHF 1,200/yr)."
        ),
        housing_norms=(
            "Campus boarding dormitories or student housing co-ops paired with "
            "SBB half-fare rail passes."
        ),
        safety_and_culture=(
            "Multilingual precision, alpine safety, and world-leading low-tuition tech hubs."
        ),
    ),
    CountryProfile(
        cca2="IE",
        cca3="IRL",
        worldbank_iso3="IRL",
        name="Ireland",
        region="Europe",
        capital="Dublin",
        currency=CurrencyCode.EUR,
        languages=["English", "Irish"],
        instruction_languages=["English"],
        climate_tags=["mild-maritime", "green-temperate"],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.TECH_HUB,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        visa_summary="Irish D-Study Visa + IRP Stamp 2 registration (~EUR 10,000 living proof).",
        post_9th_minor_rules=(
            "Under-18 Further Education entrants require a vetted host family and signed "
            "Irish guardian consent."
        ),
        work_rights="20 hrs/week during term and 40 hrs/week during holidays on Stamp 2.",
        healthcare_norms=(
            "Private student medical insurance (~EUR 550/yr) required for registration."
        ),
        housing_norms=(
            "University dormitories or vetted host-family housing with Leap transit card."
        ),
        safety_and_culture=(
            "English-speaking EU tech and pharma hub with approachable, walkable cities."
        ),
    ),
    CountryProfile(
        cca2="CZ",
        cca3="CZE",
        worldbank_iso3="CZE",
        name="Czechia",
        region="Europe",
        capital="Prague",
        currency=CurrencyCode.CZK,
        languages=["Czech"],
        instruction_languages=["Czech", "English"],
        climate_tags=["four-seasons", "continental"],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.TECH_HUB,
        ],
        visa_summary="Czech Long-Term Student Visa or Residence Permit (~EUR 6,000 funds proof).",
        post_9th_minor_rules=(
            "Under-18 technical lyceum students require notarized parental consent, a Czech "
            "adult guardian, and Domov mladeze youth dormitory housing."
        ),
        work_rights=(
            "Accredited degree students enjoy free access to the Czech "
            "labor market and employment."
        ),
        healthcare_norms="Comprehensive VZP/PVZP student medical insurance (~EUR 500/yr).",
        housing_norms="Affordable dormitories (EUR 180-320/mo) and discounted ISIC metro passes.",
        safety_and_culture=(
            "Top-10 global safety, Central European Schengen hub, and free Czech-taught study."
        ),
    ),
    CountryProfile(
        cca2="PL",
        cca3="POL",
        worldbank_iso3="POL",
        name="Poland",
        region="Europe",
        capital="Warsaw",
        currency=CurrencyCode.PLN,
        languages=["Polish"],
        instruction_languages=["Polish", "English"],
        climate_tags=["four-seasons", "continental"],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.CAMPUS_TOWN,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.TECH_HUB,
        ],
        visa_summary="Polish Type D National Student Visa and temporary Karta Pobytu card.",
        post_9th_minor_rules=(
            "Under-18 Technikum students require notarized parental consent, a Polish "
            "adult guardian, and supervised school internat accommodation."
        ),
        work_rights="Full-time accredited university students are exempt from work permits.",
        healthcare_norms="Voluntary NFZ public health plan (~PLN 55/mo) or private policy.",
        housing_norms="Affordable dormitories (EUR 140-260/mo) with 50% student rail discounts.",
        safety_and_culture=(
            "Fast-growing European engineering hub with low living costs and strong math roots."
        ),
    ),
)


SUBJECTS: tuple[SubjectInfo, ...] = (
    SubjectInfo(
        id=SubjectId.MATHEMATICS,
        name="Mathematics",
        category="STEM",
        description="Algebra, calculus, probability, and logical proof foundations.",
        typical_careers=[
            "Quantitative Analyst",
            "Data Scientist",
            "Actuary",
            "Software Architect",
        ],
    ),
    SubjectInfo(
        id=SubjectId.PHYSICS,
        name="Physics",
        category="STEM",
        description="Mechanics, electromagnetism, optics, and energy systems.",
        typical_careers=[
            "Aerospace Engineer",
            "Robotics Engineer",
            "Physicist",
            "Hardware Designer",
        ],
    ),
    SubjectInfo(
        id=SubjectId.CHEMISTRY,
        name="Chemistry",
        category="STEM",
        description="Matter, chemical reactions, materials, and organic synthesis.",
        typical_careers=[
            "Biomedical Researcher",
            "Chemical Engineer",
            "Pharmacist",
            "Materials Scientist",
        ],
    ),
    SubjectInfo(
        id=SubjectId.BIOLOGY,
        name="Biology",
        category="Health & Bio",
        description="Genetics, human physiology, microbiology, and ecosystems.",
        typical_careers=[
            "Physician",
            "Biotech Scientist",
            "Geneticist",
            "Public Health Analyst",
        ],
    ),
    SubjectInfo(
        id=SubjectId.COMPUTER_SCIENCE,
        name="Computer Science",
        category="STEM",
        description="Algorithms, programming, software architecture, and AI.",
        typical_careers=[
            "Software Engineer",
            "AI/ML Engineer",
            "Security Analyst",
            "Systems Architect",
        ],
    ),
    SubjectInfo(
        id=SubjectId.LITERATURE_WRITING,
        name="Literature & Writing",
        category="Humanities & Social",
        description="Critical reading, rhetoric, storytelling, and persuasive writing.",
        typical_careers=[
            "Journalist",
            "Corporate Counsel",
            "UX Writer",
            "Policy Analyst",
        ],
    ),
    SubjectInfo(
        id=SubjectId.HISTORY_SOCIAL,
        name="History & Social Studies",
        category="Humanities & Social",
        description="Global history, civics, law, sociology, and human behavior.",
        typical_careers=[
            "International Lawyer",
            "Diplomat",
            "Psychologist",
            "Urban Planner",
        ],
    ),
    SubjectInfo(
        id=SubjectId.ECONOMICS_BUSINESS,
        name="Economics & Business",
        category="Business & Law",
        description="Markets, finance, accounting, strategy, and entrepreneurship.",
        typical_careers=[
            "FinTech Product Lead",
            "Management Consultant",
            "Investment Analyst",
            "Founder",
        ],
    ),
    SubjectInfo(
        id=SubjectId.ART_DESIGN,
        name="Art & Design",
        category="Arts & Languages",
        description="Visual composition, spatial form, digital media, and aesthetics.",
        typical_careers=[
            "Product/UX Designer",
            "Architect",
            "3D Animator",
            "Creative Director",
        ],
    ),
    SubjectInfo(
        id=SubjectId.FOREIGN_LANGUAGES,
        name="Foreign Languages",
        category="Arts & Languages",
        description="Multilingual fluency, translation, and cross-cultural literacy.",
        typical_careers=[
            "Diplomatic Attache",
            "Localization Lead",
            "Global Business Manager",
            "Interpreter",
        ],
    ),
    SubjectInfo(
        id=SubjectId.GEOGRAPHY_EARTH,
        name="Geography & Earth Science",
        category="Applied & Health",
        description="Climate systems, GIS mapping, geology, and sustainability.",
        typical_careers=[
            "Climate Data Analyst",
            "Environmental Engineer",
            "Civil Planner",
            "GIS Specialist",
        ],
    ),
    SubjectInfo(
        id=SubjectId.PE_SPORTS,
        name="PE & Sports Science",
        category="Applied & Health",
        description="Athletic conditioning, biomechanics, nutrition, and teamwork.",
        typical_careers=[
            "Sports Physiologist",
            "Athletic Coach",
            "Physiotherapist",
            "Kinesiologist",
        ],
    ),
)


ACTIVITIES: tuple[ActivityInfo, ...] = (
    ActivityInfo(
        id=ActivityId.ROBOTICS_CODING,
        name="Robotics & Coding",
        description="Hackathons, robotics competitions, open-source software, and hardware builds.",
        related_subjects=[
            SubjectId.COMPUTER_SCIENCE,
            SubjectId.MATHEMATICS,
            SubjectId.PHYSICS,
        ],
        related_skills=["Programming", "Systems Prototyping", "Debugging"],
    ),
    ActivityInfo(
        id=ActivityId.SPORTS_ATHLETICS,
        name="Sports & Athletics",
        description="Varsity/intramural team sports, track, swimming, and fitness coaching.",
        related_subjects=[SubjectId.PE_SPORTS, SubjectId.BIOLOGY],
        related_skills=["Teamwork", "Discipline", "Biomechanics"],
    ),
    ActivityInfo(
        id=ActivityId.DEBATE_MUN,
        name="Debate & Model UN",
        description="Parliamentary debate, Model United Nations, mock trial, and public speaking.",
        related_subjects=[
            SubjectId.HISTORY_SOCIAL,
            SubjectId.LITERATURE_WRITING,
            SubjectId.FOREIGN_LANGUAGES,
        ],
        related_skills=["Rhetoric", "Negotiation", "Policy Research"],
    ),
    ActivityInfo(
        id=ActivityId.MUSIC_THEATER,
        name="Music & Theater",
        description="Orchestra, band, choir, stage production, and dramatic performance.",
        related_subjects=[
            SubjectId.ART_DESIGN,
            SubjectId.LITERATURE_WRITING,
            SubjectId.FOREIGN_LANGUAGES,
        ],
        related_skills=["Stage Presence", "Audio Production", "Ensemble Timing"],
    ),
    ActivityInfo(
        id=ActivityId.VOLUNTEERING_COMMUNITY,
        name="Volunteering & Community",
        description="Tutoring, NGO outreach, hospital volunteering, and civic drives.",
        related_subjects=[
            SubjectId.HISTORY_SOCIAL,
            SubjectId.BIOLOGY,
            SubjectId.GEOGRAPHY_EARTH,
        ],
        related_skills=["Empathy", "Civic Organizing", "Healthcare Support"],
    ),
    ActivityInfo(
        id=ActivityId.ENTREPRENEURSHIP,
        name="Entrepreneurship",
        description="Startup pitch nights, student ventures, finance clubs, and product launches.",
        related_subjects=[
            SubjectId.ECONOMICS_BUSINESS,
            SubjectId.MATHEMATICS,
            SubjectId.COMPUTER_SCIENCE,
        ],
        related_skills=["Pitching", "Unit Economics", "Go-to-Market"],
    ),
    ActivityInfo(
        id=ActivityId.ART_MEDIA,
        name="Art, Film & Digital Media",
        description="Photography, animation, school magazine, UX/UI jams, and studio art.",
        related_subjects=[
            SubjectId.ART_DESIGN,
            SubjectId.LITERATURE_WRITING,
            SubjectId.COMPUTER_SCIENCE,
        ],
        related_skills=["Visual Storytelling", "CAD/Figma", "Editorial Design"],
    ),
    ActivityInfo(
        id=ActivityId.RESEARCH_OLYMPIADS,
        name="Science Research & Olympiads",
        description="Academic olympiads (Math/Physics/Bio/CS), lab research, and science fairs.",
        related_subjects=[
            SubjectId.MATHEMATICS,
            SubjectId.PHYSICS,
            SubjectId.CHEMISTRY,
            SubjectId.BIOLOGY,
            SubjectId.COMPUTER_SCIENCE,
        ],
        related_skills=["Experimental Design", "Formal Proof", "Data Analysis"],
    ),
    ActivityInfo(
        id=ActivityId.OUTDOOR_TRAVEL,
        name="Outdoor & Eco-Travel",
        description="Hiking, mountaineering, field ecology expeditions, and cultural exchange.",
        related_subjects=[
            SubjectId.GEOGRAPHY_EARTH,
            SubjectId.BIOLOGY,
            SubjectId.PE_SPORTS,
        ],
        related_skills=["Field Navigation", "Sustainability", "Resilience"],
    ),
    ActivityInfo(
        id=ActivityId.GAMING_ESPORTS,
        name="Gaming & Esports",
        description="Competitive collegiate esports, game-dev jams, and strategy tournaments.",
        related_subjects=[
            SubjectId.COMPUTER_SCIENCE,
            SubjectId.MATHEMATICS,
            SubjectId.ART_DESIGN,
        ],
        related_skills=["Real-Time Strategy", "Game Engines", "Team Comms"],
    ),
    ActivityInfo(
        id=ActivityId.STUDENT_LEADERSHIP,
        name="Student Leadership",
        description="Student council, peer mentoring, event governance, and club treasuries.",
        related_subjects=[
            SubjectId.HISTORY_SOCIAL,
            SubjectId.ECONOMICS_BUSINESS,
            SubjectId.LITERATURE_WRITING,
        ],
        related_skills=["Governance", "Budgeting", "Conflict Resolution"],
    ),
    ActivityInfo(
        id=ActivityId.MAKER_CULINARY,
        name="Maker Lab & Culinary Arts",
        description="Woodworking, 3D printing, culinary arts, and hospitality/craft workshops.",
        related_subjects=[
            SubjectId.ART_DESIGN,
            SubjectId.CHEMISTRY,
            SubjectId.PHYSICS,
        ],
        related_skills=["Hands-on Craft", "Precision Prep", "Operations"],
    ),
)


_BOTH_TRACKS = [GradeTrack.POST_9TH, GradeTrack.POST_11TH]

MAJORS: tuple[MajorProgram, ...] = (
    MajorProgram(
        id="software_engineering_ai",
        name="Software Engineering & AI",
        field_cluster="STEM",
        description=(
            "Design scalable software systems, machine learning models, and developer tools."
        ),
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.COMPUTER_SCIENCE: 1.0,
            SubjectId.MATHEMATICS: 0.9,
            SubjectId.PHYSICS: 0.45,
            SubjectId.FOREIGN_LANGUAGES: 0.25,
        },
        activity_affinities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.GAMING_ESPORTS,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.ENTREPRENEURSHIP,
        ],
        career_outcomes=[
            "Software Engineer",
            "Machine Learning Engineer",
            "Backend Architect",
            "AI Product Developer",
        ],
        typical_study_focus=(
            "Algorithms, distributed systems, neural networks, and software testing."
        ),
    ),
    MajorProgram(
        id="robotics_mechatronics",
        name="Robotics & Mechatronics",
        field_cluster="STEM",
        description="Combine mechanical systems, embedded electronics, and autonomous control.",
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.PHYSICS: 0.95,
            SubjectId.MATHEMATICS: 0.9,
            SubjectId.COMPUTER_SCIENCE: 0.85,
            SubjectId.ART_DESIGN: 0.3,
        },
        activity_affinities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.MAKER_CULINARY,
            ActivityId.RESEARCH_OLYMPIADS,
        ],
        career_outcomes=[
            "Robotics Engineer",
            "Automation Systems Specialist",
            "Embedded Hardware Engineer",
            "Drone Systems Lead",
        ],
        typical_study_focus="Kinematics, sensors, microcontrollers, CAD, and control theory.",
    ),
    MajorProgram(
        id="data_science_analytics",
        name="Data Science & Analytics",
        field_cluster="STEM",
        description="Extract predictive insights from complex datasets using statistics and code.",
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.MATHEMATICS: 1.0,
            SubjectId.COMPUTER_SCIENCE: 0.9,
            SubjectId.ECONOMICS_BUSINESS: 0.55,
            SubjectId.GEOGRAPHY_EARTH: 0.3,
        },
        activity_affinities=[
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.ROBOTICS_CODING,
            ActivityId.ENTREPRENEURSHIP,
        ],
        career_outcomes=[
            "Data Scientist",
            "Quantitative Analyst",
            "BI Engineering Lead",
            "Applied Statistician",
        ],
        typical_study_focus="Probability, statistical inference, SQL/Python pipelines, and ML.",
    ),
    MajorProgram(
        id="cybersecurity_networks",
        name="Cybersecurity & Networks",
        field_cluster="STEM",
        description="Defend cloud infrastructure, networks, and software against cyber threats.",
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.COMPUTER_SCIENCE: 1.0,
            SubjectId.MATHEMATICS: 0.75,
            SubjectId.HISTORY_SOCIAL: 0.35,
            SubjectId.PHYSICS: 0.3,
        },
        activity_affinities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.GAMING_ESPORTS,
            ActivityId.STUDENT_LEADERSHIP,
        ],
        career_outcomes=[
            "Security Operations Engineer",
            "Penetration Tester",
            "Cloud Security Architect",
            "Incident Responder",
        ],
        typical_study_focus="Cryptography, OS internals, network defense, and digital forensics.",
    ),
    MajorProgram(
        id="mechanical_aerospace_eng",
        name="Mechanical & Aerospace Engineering",
        field_cluster="STEM",
        description=(
            "Engineer vehicles, propulsion systems, robotics, and sustainable energy hardware."
        ),
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.PHYSICS: 1.0,
            SubjectId.MATHEMATICS: 0.95,
            SubjectId.CHEMISTRY: 0.45,
            SubjectId.COMPUTER_SCIENCE: 0.45,
        },
        activity_affinities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.MAKER_CULINARY,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.OUTDOOR_TRAVEL,
        ],
        career_outcomes=[
            "Aerospace Propulsion Engineer",
            "Mechanical Design Engineer",
            "CAD Simulation Specialist",
            "EV Powertrain Engineer",
        ],
        typical_study_focus="Thermodynamics, fluid mechanics, materials strength, and CAD.",
    ),
    MajorProgram(
        id="architecture_civil_eng",
        name="Architecture & Civil Engineering",
        field_cluster="STEM",
        description="Design resilient buildings, bridges, and sustainable urban infrastructure.",
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.MATHEMATICS: 0.85,
            SubjectId.PHYSICS: 0.8,
            SubjectId.ART_DESIGN: 0.85,
            SubjectId.GEOGRAPHY_EARTH: 0.55,
        },
        activity_affinities=[
            ActivityId.ART_MEDIA,
            ActivityId.MAKER_CULINARY,
            ActivityId.OUTDOOR_TRAVEL,
        ],
        career_outcomes=[
            "Licensed Architect",
            "Structural Civil Engineer",
            "Sustainable Urban Designer",
            "BIM Project Manager",
        ],
        typical_study_focus="Structural mechanics, architectural studio, CAD/BIM, and urbanism.",
    ),
    MajorProgram(
        id="biomedical_engineering",
        name="Biomedical Engineering",
        field_cluster="Health & Bio",
        description="Build medical imaging devices, prosthetics, wearables, and diagnostic tools.",
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.BIOLOGY: 0.85,
            SubjectId.PHYSICS: 0.8,
            SubjectId.MATHEMATICS: 0.8,
            SubjectId.CHEMISTRY: 0.7,
        },
        activity_affinities=[
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.ROBOTICS_CODING,
            ActivityId.VOLUNTEERING_COMMUNITY,
        ],
        career_outcomes=[
            "Medical Device Engineer",
            "Prosthetics Designer",
            "Clinical Systems Specialist",
            "Bioinformatics Engineer",
        ],
        typical_study_focus="Biomechanics, biosensors, biomaterials, and physiological modeling.",
    ),
    MajorProgram(
        id="biotechnology_life_sciences",
        name="Biotechnology & Life Sciences",
        field_cluster="Health & Bio",
        description="Advance genomics, molecular therapeutics, and bio-sustainable manufacturing.",
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.BIOLOGY: 1.0,
            SubjectId.CHEMISTRY: 0.95,
            SubjectId.MATHEMATICS: 0.6,
            SubjectId.COMPUTER_SCIENCE: 0.4,
        },
        activity_affinities=[
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.VOLUNTEERING_COMMUNITY,
            ActivityId.OUTDOOR_TRAVEL,
        ],
        career_outcomes=[
            "Biotech R&D Scientist",
            "Genomics Analyst",
            "Pharmaceutical Process Engineer",
            "Microbiologist",
        ],
        typical_study_focus=(
            "Molecular genetics, organic biochemistry, cell culture, and bioinformatics."
        ),
    ),
    MajorProgram(
        id="medicine_premed_health",
        name="Medicine, Pre-Med & Public Health",
        field_cluster="Health & Bio",
        description=(
            "Prepare for clinical medical practice, epidemiology, and global health policy."
        ),
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.BIOLOGY: 1.0,
            SubjectId.CHEMISTRY: 0.9,
            SubjectId.LITERATURE_WRITING: 0.45,
            SubjectId.HISTORY_SOCIAL: 0.4,
        },
        activity_affinities=[
            ActivityId.VOLUNTEERING_COMMUNITY,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.STUDENT_LEADERSHIP,
        ],
        career_outcomes=[
            "Medical Doctor (MD/MBBS Track)",
            "Epidemiologist",
            "Global Public Health Officer",
            "Clinical Researcher",
        ],
        typical_study_focus="Human anatomy, pharmacology, clinical ethics, and epidemiology.",
    ),
    MajorProgram(
        id="psychology_cognitive_science",
        name="Psychology & Cognitive Science",
        field_cluster="Health & Bio",
        description="Study human cognition, mental health, neuroscience, and user behavior.",
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.BIOLOGY: 0.75,
            SubjectId.HISTORY_SOCIAL: 0.85,
            SubjectId.LITERATURE_WRITING: 0.7,
            SubjectId.MATHEMATICS: 0.55,
        },
        activity_affinities=[
            ActivityId.VOLUNTEERING_COMMUNITY,
            ActivityId.DEBATE_MUN,
            ActivityId.STUDENT_LEADERSHIP,
        ],
        career_outcomes=[
            "Clinical Psychologist",
            "UX Researcher",
            "Behavioral Neuroscientist",
            "Organizational Consultant",
        ],
        typical_study_focus="Cognitive neuroscience, research methods, and behavioral psychology.",
    ),
    MajorProgram(
        id="economics_fintech",
        name="Economics & FinTech",
        field_cluster="Business & Law",
        description="Analyze markets, monetary policy, quantitative finance, and digital payments.",
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.ECONOMICS_BUSINESS: 1.0,
            SubjectId.MATHEMATICS: 0.9,
            SubjectId.COMPUTER_SCIENCE: 0.55,
            SubjectId.HISTORY_SOCIAL: 0.45,
        },
        activity_affinities=[
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.DEBATE_MUN,
            ActivityId.RESEARCH_OLYMPIADS,
        ],
        career_outcomes=[
            "Financial Economist",
            "FinTech Product Manager",
            "Risk Analyst",
            "Venture Capital Associate",
        ],
        typical_study_focus=(
            "Econometrics, macroeconomics, financial modeling, and payment systems."
        ),
    ),
    MajorProgram(
        id="international_business_mgmt",
        name="International Business & Management",
        field_cluster="Business & Law",
        description="Lead cross-border operations, global strategy, marketing, and supply chains.",
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.ECONOMICS_BUSINESS: 1.0,
            SubjectId.FOREIGN_LANGUAGES: 0.75,
            SubjectId.MATHEMATICS: 0.55,
            SubjectId.LITERATURE_WRITING: 0.5,
        },
        activity_affinities=[
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.STUDENT_LEADERSHIP,
            ActivityId.DEBATE_MUN,
        ],
        career_outcomes=[
            "Global Operations Manager",
            "Management Consultant",
            "Supply Chain Strategist",
            "Brand Director",
        ],
        typical_study_focus=(
            "Corporate finance, global trade, operations, and cross-cultural teams."
        ),
    ),
    MajorProgram(
        id="law_international_relations",
        name="Law & International Relations",
        field_cluster="Business & Law",
        description="Examine constitutional law, diplomacy, treaties, and global governance.",
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.HISTORY_SOCIAL: 1.0,
            SubjectId.LITERATURE_WRITING: 0.9,
            SubjectId.FOREIGN_LANGUAGES: 0.75,
            SubjectId.ECONOMICS_BUSINESS: 0.5,
        },
        activity_affinities=[
            ActivityId.DEBATE_MUN,
            ActivityId.STUDENT_LEADERSHIP,
            ActivityId.VOLUNTEERING_COMMUNITY,
        ],
        career_outcomes=[
            "International Corporate Lawyer",
            "Foreign Service Diplomat",
            "Policy Advisor",
            "Arbitration Specialist",
        ],
        typical_study_focus="Public international law, comparative politics, and legal writing.",
    ),
    MajorProgram(
        id="entrepreneurship_product_mgmt",
        name="Entrepreneurship & Product Management",
        field_cluster="Business & Law",
        description="Launch ventures and guide digital products from user discovery to scale.",
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.ECONOMICS_BUSINESS: 0.9,
            SubjectId.COMPUTER_SCIENCE: 0.65,
            SubjectId.ART_DESIGN: 0.55,
            SubjectId.LITERATURE_WRITING: 0.6,
        },
        activity_affinities=[
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.STUDENT_LEADERSHIP,
            ActivityId.ROBOTICS_CODING,
        ],
        career_outcomes=[
            "Startup Founder",
            "Technical Product Manager",
            "Growth Strategist",
            "Innovation Lead",
        ],
        typical_study_focus="Venture creation, product discovery, unit economics, and agile teams.",
    ),
    MajorProgram(
        id="ux_digital_product_design",
        name="UX & Digital Product Design",
        field_cluster="Creative & Applied",
        description=(
            "Craft intuitive interfaces, design systems, and interactive digital experiences."
        ),
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.ART_DESIGN: 1.0,
            SubjectId.COMPUTER_SCIENCE: 0.7,
            SubjectId.LITERATURE_WRITING: 0.55,
            SubjectId.ECONOMICS_BUSINESS: 0.4,
        },
        activity_affinities=[
            ActivityId.ART_MEDIA,
            ActivityId.GAMING_ESPORTS,
            ActivityId.ENTREPRENEURSHIP,
        ],
        career_outcomes=[
            "Product Designer (UI/UX)",
            "Design Systems Lead",
            "Interaction Prototyper",
            "Creative Technologist",
        ],
        typical_study_focus=(
            "Human-computer interaction, visual typography, prototyping, and research."
        ),
    ),
    MajorProgram(
        id="media_film_graphic_arts",
        name="Graphic Design, Media & Animation",
        field_cluster="Creative & Applied",
        description="Produce visual storytelling, 3D animation, brand identity, and cinema.",
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.ART_DESIGN: 1.0,
            SubjectId.LITERATURE_WRITING: 0.75,
            SubjectId.HISTORY_SOCIAL: 0.45,
            SubjectId.COMPUTER_SCIENCE: 0.4,
        },
        activity_affinities=[
            ActivityId.ART_MEDIA,
            ActivityId.MUSIC_THEATER,
            ActivityId.GAMING_ESPORTS,
        ],
        career_outcomes=[
            "3D Character & Motion Animator",
            "Art Director",
            "Film/Media Producer",
            "Brand Identity Designer",
        ],
        typical_study_focus=(
            "Visual composition, motion graphics, narrative film, and 3D pipelines."
        ),
    ),
    MajorProgram(
        id="culinary_hospitality_mgmt",
        name="Culinary Arts & Hospitality Management",
        field_cluster="Creative & Applied",
        description=(
            "Master culinary craft, luxury hotel operations, and food service entrepreneurship."
        ),
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.ECONOMICS_BUSINESS: 0.75,
            SubjectId.FOREIGN_LANGUAGES: 0.8,
            SubjectId.CHEMISTRY: 0.5,
            SubjectId.ART_DESIGN: 0.6,
        },
        activity_affinities=[
            ActivityId.MAKER_CULINARY,
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.OUTDOOR_TRAVEL,
            ActivityId.STUDENT_LEADERSHIP,
        ],
        career_outcomes=[
            "Executive Chef & Restaurateur",
            "Luxury Hotel General Manager",
            "Food Science Innovator",
            "Event Operations Director",
        ],
        typical_study_focus=(
            "Culinary technique, revenue management, hospitality service, and food lab."
        ),
    ),
    MajorProgram(
        id="sports_science_kinesiology",
        name="Sports Science & Kinesiology",
        field_cluster="Creative & Applied",
        description="Optimize athletic performance, rehabilitation, biomechanics, and nutrition.",
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.PE_SPORTS: 1.0,
            SubjectId.BIOLOGY: 0.9,
            SubjectId.CHEMISTRY: 0.45,
            SubjectId.ECONOMICS_BUSINESS: 0.35,
        },
        activity_affinities=[
            ActivityId.SPORTS_ATHLETICS,
            ActivityId.OUTDOOR_TRAVEL,
            ActivityId.VOLUNTEERING_COMMUNITY,
        ],
        career_outcomes=[
            "Sports Physiologist",
            "Athletic Performance Coach",
            "Physiotherapist",
            "Sports Management Director",
        ],
        typical_study_focus=(
            "Exercise physiology, biomechanics, sports nutrition, and injury rehab."
        ),
    ),
    MajorProgram(
        id="environmental_earth_science",
        name="Environmental & Earth Science",
        field_cluster="Social & Languages",
        description="Solve climate, water, ecology, and renewable-energy transition challenges.",
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.GEOGRAPHY_EARTH: 1.0,
            SubjectId.BIOLOGY: 0.8,
            SubjectId.CHEMISTRY: 0.75,
            SubjectId.MATHEMATICS: 0.5,
        },
        activity_affinities=[
            ActivityId.OUTDOOR_TRAVEL,
            ActivityId.VOLUNTEERING_COMMUNITY,
            ActivityId.RESEARCH_OLYMPIADS,
        ],
        career_outcomes=[
            "Climate & Sustainability Consultant",
            "GIS Geospatial Analyst",
            "Renewable Energy Planner",
            "Hydrologist",
        ],
        typical_study_focus="Climate modeling, GIS spatial analysis, ecology, and green systems.",
    ),
    MajorProgram(
        id="modern_languages_linguistics",
        name="Modern Languages & Global Communication",
        field_cluster="Social & Languages",
        description="Bridge cultures through multilingual fluency, linguistics, and global media.",
        grade_tracks=_BOTH_TRACKS,
        subject_weights={
            SubjectId.FOREIGN_LANGUAGES: 1.0,
            SubjectId.LITERATURE_WRITING: 0.9,
            SubjectId.HISTORY_SOCIAL: 0.7,
            SubjectId.ART_DESIGN: 0.3,
        },
        activity_affinities=[
            ActivityId.DEBATE_MUN,
            ActivityId.MUSIC_THEATER,
            ActivityId.OUTDOOR_TRAVEL,
            ActivityId.VOLUNTEERING_COMMUNITY,
        ],
        career_outcomes=[
            "Computational Linguist",
            "Conference Interpreter",
            "International Media Editor",
            "Cross-Cultural Communications Lead",
        ],
        typical_study_focus=(
            "Applied linguistics, translation studies, rhetoric, and area cultures."
        ),
    ),
)


INSTITUTIONS: tuple[Institution, ...] = (
    # --- TRACK 1: 14 post-9th Institutions (1 per country) ---
    Institution(
        id="inst-us-simons-rock",
        name="Bard College at Simon's Rock (Early College)",
        country_code="US",
        city="Great Barrington, MA",
        grade_track=GradeTrack.POST_9TH,
        pathway_type="Early College (Post-9th/10th Residential)",
        credential="Associate of Arts (AA) + BA Pathway",
        duration_years=2.0,
        instruction_languages=["English"],
        offered_major_ids=[
            "software_engineering_ai",
            "biotechnology_life_sciences",
            "medicine_premed_health",
            "psychology_cognitive_science",
            "law_international_relations",
            "media_film_graphic_arts",
            "environmental_earth_science",
            "modern_languages_linguistics",
        ],
        campus_activities=[
            ActivityId.DEBATE_MUN,
            ActivityId.MUSIC_THEATER,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.ART_MEDIA,
            ActivityId.VOLUNTEERING_COMMUNITY,
            ActivityId.OUTDOOR_TRAVEL,
        ],
        lifestyle_tags=[
            LifestyleTag.CAMPUS_TOWN,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.ENGLISH_FRIENDLY,
        ],
        annual_cost_usd=_usd_cost(61500, 1800, 6800, 1600, 1100),
        scholarship_note=(
            "Need-based and merit scholarships cover 20%-75% of tuition for qualified "
            "early-college applicants."
        ),
        part_time_work_note=(
            "F-1 students may work up to 20 hrs/wk on campus with parental sign-off."
        ),
        official_url="https://simons-rock.edu",
        summary=(
            "Pioneering US residential early college admitting motivated students directly "
            "after 9th or 10th grade into accredited AA/BA seminars."
        ),
        schedule=_sched(
            admissions_process=(
                "Holistic online application with 9th/10th transcripts, teacher recommendations, "
                "essays, and admissions interview."
            ),
            credit_and_study_system=(
                "12-16 US semester credits per term in small 12-person seminar courses toward "
                "an AA or 4-year BA."
            ),
            attendance_and_grading=(
                "Mandatory seminar attendance; US A-F letter grading (4.0 GPA) with mid-term "
                "faculty evaluations."
            ),
            academic_prerequisites=(
                "Successful 9th or 10th grade completion with strong readiness for college "
                "writing and quantitative reasoning."
            ),
            standardized_exams="SAT/ACT optional for all early-college applicants.",
            language_requirement="TOEFL iBT 90+ or IELTS 6.5+ for non-native English speakers.",
            portfolio_or_interview="Mandatory admissions interview; optional arts portfolio.",
            age_and_guardian_rule=(
                "Post-9th minor policy: minimum age 14-15; requires signed parental consent, "
                "a designated US emergency guardian, and mandatory supervised campus dormitories "
                "in Years 1-2."
            ),
            academic_calendar=(
                "Two 15-week semesters: late August to mid-December and January to May."
            ),
            typical_class_hours="16-20 class and lab hours/week plus 20+ hours seminar prep.",
            daily_blocks=[
                ("08:30-10:00", "Morning Seminar / Quantitative Workshop"),
                ("10:30-12:30", "Core Humanities or Science Lab"),
                ("13:30-15:30", "Studio Arts, CS Lab, or Writing Center"),
                ("16:00-18:00", "Clubs, Theater, Debate & Outdoor Recreation"),
                ("19:30-21:30", "Supervised Dorm Study Hours & Faculty Office Hours"),
            ],
            milestones=[
                ("Oct-Nov", "Early Action application & interview window"),
                ("Jan 15", "Priority Regular Decision & financial aid deadline"),
                ("Mar-Apr", "Admission decisions, I-20 issuance & guardian sign-off"),
                ("Aug 20", "Campus move-in, orientation & academic advising"),
            ],
            visa_lead_time="12-16 weeks for I-20 issuance, SEVIS fee, and US F-1 visa interview.",
        ),
    ),
    Institution(
        id="inst-gb-city-islington",
        name="City and Islington College (Sixth Form & Applied Science)",
        country_code="GB",
        city="London",
        grade_track=GradeTrack.POST_9TH,
        pathway_type="UK Sixth Form & Further Education College",
        credential="A-Levels / BTEC Level 3 Extended Diploma",
        duration_years=2.0,
        instruction_languages=["English"],
        offered_major_ids=[
            "software_engineering_ai",
            "biomedical_engineering",
            "medicine_premed_health",
            "psychology_cognitive_science",
            "economics_fintech",
            "law_international_relations",
            "media_film_graphic_arts",
            "sports_science_kinesiology",
        ],
        campus_activities=[
            ActivityId.DEBATE_MUN,
            ActivityId.SPORTS_ATHLETICS,
            ActivityId.ROBOTICS_CODING,
            ActivityId.ART_MEDIA,
            ActivityId.STUDENT_LEADERSHIP,
            ActivityId.VOLUNTEERING_COMMUNITY,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        annual_cost_usd=_usd_cost(16800, 1900, 4600, 1900, 800),
        scholarship_note=(
            "International Sixth Form merit bursaries up to GBP 2,500; UCAS progression "
            "advising to top UK universities."
        ),
        part_time_work_note="Up to 10 hrs/week during term for FE students aged 16+.",
        official_url="https://www.candi.ac.uk",
        summary=(
            "London public Sixth Form and Applied Science college offering post-9th/10th "
            "A-Levels and BTEC diplomas for direct UCAS university entry."
        ),
        schedule=_sched(
            admissions_process=(
                "Direct international application with 9th/10th transcripts, subject choices, "
                "and online academic interview."
            ),
            credit_and_study_system=(
                "3-4 focused A-Level subjects or BTEC Level 3 Extended Diploma units over 2 years."
            ),
            attendance_and_grading=(
                "Strict 95% attendance requirement; A*-E A-Level or Distinction/Merit/Pass "
                "grading with May/June national exams."
            ),
            academic_prerequisites=(
                "9th/10th grade completion (5 GCSEs at C/4+ equivalent including Math & English)."
            ),
            standardized_exams="No SAT required; internal diagnostic placement on arrival.",
            language_requirement="IELTS UKVI 5.5-6.0 overall.",
            portfolio_or_interview="Mandatory online academic interview; media portfolio optional.",
            age_and_guardian_rule=(
                "Post-9th minor rule: minimum age 15-16; under-18 students require a "
                "UK-registered private guardian and vetted London homestay or youth residence."
            ),
            academic_calendar="September to June across three UK academic terms.",
            typical_class_hours="22-25 guided teaching hours/week plus supervised tutorial hours.",
            daily_blocks=[
                ("09:00-12:00", "Core A-Level / BTEC Morning Lectures & Labs"),
                ("12:45-15:30", "Afternoon Subject Workshops & UCAS Tutoring"),
                ("15:45-17:30", "Debate, Coding Club, or Sports Enrichment"),
                ("18:30-20:30", "Homestay Dinner & Independent Revision"),
            ],
            milestones=[
                ("Nov-Feb", "International Sixth Form applications open"),
                ("Mar-Apr", "Academic interviews & conditional offer / CAS issuance"),
                ("Jun", "Guardian & London homestay confirmation"),
                ("Sep 01", "London induction, ID check & timetable registration"),
            ],
            visa_lead_time="8-12 weeks for CAS verification and UK Child Student / Student visa.",
        ),
    ),
    Institution(
        id="inst-de-fos-munich",
        name="Stadtische Fachoberschule Munchen (Tech & Design)",
        country_code="DE",
        city="Munich",
        grade_track=GradeTrack.POST_9TH,
        pathway_type="German Fachoberschule (FOS Vocational-Academic)",
        credential="Fachhochschulreife (Applied University Entrance)",
        duration_years=2.0,
        instruction_languages=["German", "English"],
        offered_major_ids=[
            "software_engineering_ai",
            "robotics_mechatronics",
            "mechanical_aerospace_eng",
            "architecture_civil_eng",
            "ux_digital_product_design",
            "media_film_graphic_arts",
            "international_business_mgmt",
        ],
        campus_activities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.MAKER_CULINARY,
            ActivityId.ART_MEDIA,
            ActivityId.SPORTS_ATHLETICS,
            ActivityId.OUTDOOR_TRAVEL,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.TECH_HUB,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        annual_cost_usd=_usd_cost(950, 900, 3900, 1500, 650),
        scholarship_note=(
            "Public Bavarian FOS charges near-zero tuition; Year-11 industry internships "
            "often pay EUR 450-700/month stipends."
        ),
        part_time_work_note="Includes mandatory 20-week industry internship rotation in Year 11.",
        official_url="https://www.fos-muenchen.de",
        summary=(
            "Public Munich upper-secondary technical and design college pairing classroom study "
            "with real industry workshops leading to university entrance."
        ),
        schedule=_sched(
            admissions_process=(
                "Bavarian transcript recognition (Zeugnisanerkennung) and track placement "
                "screening (Tech, Design, or Business)."
            ),
            credit_and_study_system=(
                "Year 11 alternates 2-week school and internship blocks; Year 12 leads to "
                "state Fachabitur exams."
            ),
            attendance_and_grading=(
                "Compulsory attendance; German 1.0 (best) to 6.0 grading plus practical "
                "internship supervisor reports."
            ),
            academic_prerequisites=(
                "Mittlere Reife / 9th-10th school certificate with solid mathematics and "
                "technical aptitude."
            ),
            standardized_exams="No SAT required; Design applicants complete a drawing test.",
            language_requirement="German B1/B2 plus English B1.",
            portfolio_or_interview="Design portfolio required for Design branch; placement talk.",
            age_and_guardian_rule=(
                "Post-9th minor rule: minimum age 15-16; requires notarized parental consent, "
                "a Munich adult legal guardian, and Jugendwohnheim or host housing."
            ),
            academic_calendar="Mid-September to late July (Bavarian school calendar).",
            typical_class_hours="30-34 hours/week (or full workdays during internship weeks).",
            daily_blocks=[
                ("08:00-13:00", "Core Math, Physics, Tech/Design & Languages"),
                ("13:30-15:30", "CAD Workshop, Programming Lab, or Studio"),
                ("16:00-18:00", "Robotics / Maker Club & Bavarian Transit Sports"),
                ("18:30-20:30", "Youth Residence Dinner & Homework"),
            ],
            milestones=[
                ("Feb-Mar", "Official application & transcript recognition"),
                ("Apr-May", "Design aptitude test & Year-11 internship placement"),
                ("Jun-Jul", "Legal guardian notarization & Sperrkonto visa filing"),
                ("Sep 10", "First day of Bavarian school year"),
            ],
            visa_lead_time="10-14 weeks for German National D Visa and blocked account.",
        ),
    ),
    Institution(
        id="inst-ca-dawson-cegep",
        name="Dawson College (Quebec CEGEP)",
        country_code="CA",
        city="Montreal, QC",
        grade_track=GradeTrack.POST_9TH,
        pathway_type="Quebec CEGEP (Pre-University & Technical College)",
        credential="Diploma of College Studies (DEC)",
        duration_years=2.0,
        instruction_languages=["English"],
        offered_major_ids=[
            "software_engineering_ai",
            "data_science_analytics",
            "biotechnology_life_sciences",
            "medicine_premed_health",
            "psychology_cognitive_science",
            "economics_fintech",
            "media_film_graphic_arts",
            "sports_science_kinesiology",
        ],
        campus_activities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.DEBATE_MUN,
            ActivityId.SPORTS_ATHLETICS,
            ActivityId.ART_MEDIA,
            ActivityId.VOLUNTEERING_COMMUNITY,
            ActivityId.STUDENT_LEADERSHIP,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(13200, 1300, 4200, 1400, 700),
        scholarship_note=(
            "Entrance merit awards and direct Year-2 university credit standing at McGill "
            "and Canadian universities."
        ),
        part_time_work_note="Up to 24 hrs/week off-campus with Canadian Study Permit.",
        official_url="https://www.dawsoncollege.qc.ca",
        summary=(
            "Flagship English-language Montreal CEGEP offering post-secondary Pre-University "
            "and Technical DEC diplomas right after secondary/9th-10th tracks."
        ),
        schedule=_sched(
            admissions_process=(
                "Centralized SRAM Quebec application portal evaluating grades and prerequisite "
                "math/science courses."
            ),
            credit_and_study_system=(
                "4-semester Pre-University DEC (2 yrs) or 6-semester Career Technical DEC (3 yrs)."
            ),
            attendance_and_grading=(
                "80%+ lab/class attendance; percentage grading converted to Quebec R-Score."
            ),
            academic_prerequisites=(
                "Secondary completion equivalent (Grade 9/10-11 with Algebra and Science)."
            ),
            standardized_exams="No SAT required.",
            language_requirement="IELTS 6.5 or Duolingo 115.",
            portfolio_or_interview="Portfolio required for 3D Animation and Illustration only.",
            age_and_guardian_rule=(
                "Post-9th minor rule: minimum age 15-16; under-17 students require a notarized "
                "Canadian Custodianship Declaration (IMM 5646) and Montreal homestay or dorm."
            ),
            academic_calendar="Fall (Aug-Dec) and Winter (Jan-May) semesters.",
            typical_class_hours=(
                "24-28 hours/week across lectures, labs, and complementary courses."
            ),
            daily_blocks=[
                ("08:30-11:30", "Science, Math, or Computing Core Lectures"),
                ("12:00-13:00", "Campus Commons Lunch & Student Clubs"),
                ("13:00-16:00", "Laboratory Sessions or Humanities Seminars"),
                ("16:15-18:00", "Debate, Athletics, or Robotics Society"),
                ("19:00-21:00", "Homestay / Residence Study Block"),
            ],
            milestones=[
                ("Jan-Mar 01", "SRAM Round 1 international application deadline"),
                ("Apr", "Admission decision & Quebec CAQ filing"),
                ("May-Jul", "IMM 5646 custodianship & Canadian Study Permit"),
                ("Aug 22", "Montreal orientation & fall classes start"),
            ],
            visa_lead_time="10-14 weeks for Quebec CAQ plus Canadian Study Permit.",
        ),
    ),
    Institution(
        id="inst-jp-tokyo-kosen",
        name="National Institute of Technology, Tokyo College (Tokyo Kosen)",
        country_code="JP",
        city="Hachioji, Tokyo",
        grade_track=GradeTrack.POST_9TH,
        pathway_type="Japanese Kosen (5-Year College of Technology)",
        credential="Associate of Engineering",
        duration_years=5.0,
        instruction_languages=["Japanese", "English"],
        offered_major_ids=[
            "software_engineering_ai",
            "robotics_mechatronics",
            "cybersecurity_networks",
            "mechanical_aerospace_eng",
            "biomedical_engineering",
        ],
        campus_activities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.MAKER_CULINARY,
            ActivityId.SPORTS_ATHLETICS,
            ActivityId.GAMING_ESPORTS,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(3600, 1100, 3600, 1200, 600),
        scholarship_note=(
            "MEXT Kosen Scholarship covers 100% of tuition plus JPY 117,000/month living stipend."
        ),
        part_time_work_note="Up to 28 hrs/week from Year 2 with immigration work permit.",
        official_url="https://www.tokyo-ct.ac.jp",
        summary=(
            "Renowned 5-year Japanese engineering college admitting 15-year-old post-9th "
            "graduates into hands-on robotics, CS, and mechanical engineering."
        ),
        schedule=_sched(
            admissions_process=(
                "MEXT embassy/university screening or Kosen international exam plus technical "
                "interview."
            ),
            credit_and_study_system=(
                "5-year integrated curriculum combining high school general studies and "
                "university-grade engineering (167+ credits)."
            ),
            attendance_and_grading=(
                "80%+ mandatory attendance; 0-100 scale with 60% passing threshold."
            ),
            academic_prerequisites=(
                "9-year junior high school graduation with strong mathematics and physics."
            ),
            standardized_exams="Kosen Math, Physics, and English entrance exam.",
            language_requirement="JLPT N3-N2 (or 1-year intensive Japanese prep before Year 1).",
            portfolio_or_interview="Mandatory academic motivation and STEM interview.",
            age_and_guardian_rule=(
                "Post-9th minor rule: minimum age 15; requires parental consent, institutional "
                "guardianship, and mandatory supervised Kokusai-ryo dormitory in Years 1-2."
            ),
            academic_calendar="April to March (Spring: Apr-Sep, Fall: Oct-Mar).",
            typical_class_hours="30-34 hours/week including afternoon engineering workshops.",
            daily_blocks=[
                ("08:50-12:00", "Mathematics, Physics & Engineering Core"),
                ("13:00-16:15", "Robotics Lab, Machine Shop, or Programming Studio"),
                ("16:30-18:30", "Bukatsu Clubs (Robocon, Esports, Athletics)"),
                ("18:30-20:00", "Dormitory Cafeteria Dinner & Bath"),
                ("20:00-22:00", "Supervised Dorm Study & Peer Mentoring"),
            ],
            milestones=[
                ("May-Jul", "MEXT Kosen embassy screening & written tests"),
                ("Aug-Sep", "Interviews & Tokyo Kosen department placement"),
                ("Dec-Jan", "CoE & Student Visa dossier submission"),
                ("Apr 05", "Entrance ceremony & dormitory move-in"),
            ],
            visa_lead_time="10-14 weeks for Certificate of Eligibility and Japanese Student Visa.",
        ),
    ),
    Institution(
        id="inst-nl-roc-amsterdam",
        name="ROC van Amsterdam & Flevoland (MBO Level 4 College)",
        country_code="NL",
        city="Amsterdam",
        grade_track=GradeTrack.POST_9TH,
        pathway_type="Dutch MBO Level 4 Practical & Applied College",
        credential="MBO-4 Diploma (HBO University Access)",
        duration_years=3.0,
        instruction_languages=["Dutch", "English"],
        offered_major_ids=[
            "software_engineering_ai",
            "cybersecurity_networks",
            "international_business_mgmt",
            "ux_digital_product_design",
            "media_film_graphic_arts",
            "culinary_hospitality_mgmt",
        ],
        campus_activities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.MAKER_CULINARY,
            ActivityId.ART_MEDIA,
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.SPORTS_ATHLETICS,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(3400, 1000, 4100, 1500, 700),
        scholarship_note=(
            "Low statutory Dutch MBO tuition plus paid BPV industry apprenticeships in Years 2-3."
        ),
        part_time_work_note="16 hrs/wk (non-EU TWV) plus structured paid BPV work placements.",
        official_url="https://www.rocva.nl",
        summary=(
            "Amsterdam practical college delivering post-9th MBO-4 diplomas in software, UX, "
            "media, business, and culinary arts with direct HBO university access."
        ),
        schedule=_sched(
            admissions_process=(
                "Online intake application, Dutch/English placement check, and study-choice "
                "interview."
            ),
            credit_and_study_system=(
                "BOL full-time project modules combined with accredited BPV company internships."
            ),
            attendance_and_grading=(
                "Compulsory practical attendance; Dutch 1-10 grading (5.5 pass)."
            ),
            academic_prerequisites="VMBO-T / 9th-10th school diploma with solid attendance.",
            standardized_exams="No SAT required.",
            language_requirement="IELTS 5.5 for English tracks or Dutch NT2-B1 for Dutch tracks.",
            portfolio_or_interview=(
                "Mandatory intake interview plus creative work sample for Media."
            ),
            age_and_guardian_rule=(
                "Post-9th minor rule: minimum age 15-16; requires parental consent, a Dutch "
                "emergency guardian, and verified youth student housing."
            ),
            academic_calendar="September to July across 4 study periods.",
            typical_class_hours="26-30 hours/week of studio workshops and project sprints.",
            daily_blocks=[
                ("09:00-12:15", "Applied Studio, Coding, or Hospitality Kitchen Lab"),
                ("13:00-16:00", "Team Project Sprint & Language Coaching"),
                ("16:15-18:00", "Tech/Media Lab Open Hours & Sports"),
                ("19:00-21:00", "Student Residence Dinner & Project Prep"),
            ],
            milestones=[
                ("Jan-Apr 01", "Early intake registration & orientation interview"),
                ("May", "Language verification & DUWO/youth room reservation"),
                ("Jun-Jul", "MVV/IND permit processing & guardian confirmation"),
                ("Sep 01", "Amsterdam campus onboarding & laptop setup"),
            ],
            visa_lead_time="8-12 weeks for MVV visa and Dutch IND residence permit.",
        ),
    ),
    Institution(
        id="inst-au-tafe-nsw",
        name="TAFE NSW Sydney (Senior Technical & Diploma College)",
        country_code="AU",
        city="Sydney",
        grade_track=GradeTrack.POST_9TH,
        pathway_type="Australian TAFE Vocational & University Pathway",
        credential="Certificate IV + Diploma (Uni Credit Transfer)",
        duration_years=2.0,
        instruction_languages=["English"],
        offered_major_ids=[
            "software_engineering_ai",
            "cybersecurity_networks",
            "architecture_civil_eng",
            "ux_digital_product_design",
            "culinary_hospitality_mgmt",
            "sports_science_kinesiology",
            "environmental_earth_science",
        ],
        campus_activities=[
            ActivityId.SPORTS_ATHLETICS,
            ActivityId.MAKER_CULINARY,
            ActivityId.OUTDOOR_TRAVEL,
            ActivityId.ROBOTICS_CODING,
            ActivityId.ART_MEDIA,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        annual_cost_usd=_usd_cost(12800, 1600, 4600, 1700, 850),
        scholarship_note=(
            "10%-15% international VET bursaries plus guaranteed Year-2 university credit "
            "transfer to UTS and Macquarie."
        ),
        part_time_work_note="48 hrs/fortnight during term and unlimited in breaks on Subclass 500.",
        official_url="https://www.tafensw.edu.au",
        summary=(
            "Sydney's flagship public technical college offering practical post-9th/10th "
            "Certificate IV and Diploma pathways into Australian industry and Year-2 uni."
        ),
        schedule=_sched(
            admissions_process=(
                "TAFE International portal submission with 9th/10th transcripts and welfare "
                "arrangement selection."
            ),
            credit_and_study_system=(
                "Competency-based practical modules combining labs, studio builds, and diplomas."
            ),
            attendance_and_grading=(
                "80% minimum attendance under visa rules; Competent / Not Yet Competent grading."
            ),
            academic_prerequisites="Year 9/10 completion with pass marks in English and Math.",
            standardized_exams="No SAT required.",
            language_requirement="IELTS 5.5 overall (no band below 5.0).",
            portfolio_or_interview="Portfolio recommended for Architecture and UX Design streams.",
            age_and_guardian_rule=(
                "Post-9th minor rule: minimum age 15-16; requires mandatory CAAW welfare "
                "letter, TAFE-approved guardian, and vetted Sydney homestay until age 18."
            ),
            academic_calendar="Two main intakes: February-June and July-November.",
            typical_class_hours="20-24 contact hours/week across workshops and computer labs.",
            daily_blocks=[
                ("09:00-12:30", "Technical Workshop, Kitchen, or Networking Lab"),
                ("13:30-16:00", "Applied Studio & Industry Competency Assessment"),
                ("16:15-18:00", "Coastal Sports, Surf/Fitness, or Coding Club"),
                ("19:00-21:00", "Homestay Dinner & Study"),
            ],
            milestones=[
                ("Aug-Oct", "Application & CAAW under-18 welfare assessment"),
                ("Nov", "Offer acceptance, OSHC health cover & CoE issuance"),
                ("Dec", "Australian Subclass 500 visa & Sydney homestay match"),
                ("Feb 03", "Sydney campus orientation & Opal transit setup"),
            ],
            visa_lead_time="8-12 weeks for CoE, CAAW welfare approval, and Subclass 500 visa.",
        ),
    ),
    Institution(
        id="inst-sg-nanyang-poly",
        name="Nanyang Polytechnic (Polytechnic Foundation & Diploma)",
        country_code="SG",
        city="Singapore",
        grade_track=GradeTrack.POST_9TH,
        pathway_type="Singapore Polytechnic Foundation + Diploma Track",
        credential="PFP + 3-Year Applied Diploma",
        duration_years=3.5,
        instruction_languages=["English"],
        offered_major_ids=[
            "software_engineering_ai",
            "robotics_mechatronics",
            "data_science_analytics",
            "biomedical_engineering",
            "medicine_premed_health",
            "ux_digital_product_design",
            "media_film_graphic_arts",
            "international_business_mgmt",
        ],
        campus_activities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.ART_MEDIA,
            ActivityId.GAMING_ESPORTS,
            ActivityId.STUDENT_LEADERSHIP,
            ActivityId.VOLUNTEERING_COMMUNITY,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(9800, 900, 3600, 1400, 700),
        scholarship_note=(
            "MOE Tuition Grant (~50% subsidy) plus NYP merit scholarships up to SGD 3,000/yr."
        ),
        part_time_work_note="Up to 16 hrs/week during term plus final-year industry internship.",
        official_url="https://www.nyp.edu.sg",
        summary=(
            "Leading Singapore polytechnic with English-taught tech, biomedical, design, and "
            "business diplomas accessible via post-9th/10th foundation pathways."
        ),
        schedule=_sched(
            admissions_process=(
                "International Direct / PFP admission via NYP entrance assessments and "
                "interview."
            ),
            credit_and_study_system=(
                "Credit-unit modular curriculum with industry studio projects and a mandatory "
                "12-24 week final-year internship."
            ),
            attendance_and_grading=(
                "85%+ attendance; 4.0 GPA scale combining continuous lab projects and exams."
            ),
            academic_prerequisites=(
                "Strong 9th/10th or O-Level Math, Science, and English transcripts."
            ),
            standardized_exams="NYP Math and English entrance test (if lacking O-Levels).",
            language_requirement="IELTS 6.0 or TOEFL iBT 78+.",
            portfolio_or_interview="Portfolio and interview required for Design and Media tracks.",
            age_and_guardian_rule=(
                "Post-9th minor rule: minimum age 15-16; under-18 students require a local "
                "Singapore adult sponsor/guardian and approved student hostel housing."
            ),
            academic_calendar="April-August and October-February semesters.",
            typical_class_hours="25-28 hours/week across tutorials, labs, and project studios.",
            daily_blocks=[
                ("09:00-12:00", "Core Engineering, Bio, or Design Lecture & Lab"),
                ("12:00-13:00", "Food Court Lunch & Peer Study"),
                ("13:00-16:30", "Hands-On Polytechnic Studio & Industry Project"),
                ("17:00-19:00", "CCA Co-Curricular Activities & Esports/Robotics"),
                ("19:30-21:30", "Hostel Dinner & Group Assignment Review"),
            ],
            milestones=[
                ("Oct-Nov", "International online application & transcript upload"),
                ("Dec-Jan", "Entrance test & Design/STEM interviews"),
                ("Feb", "MOE Tuition Grant sign-up & ICA SOLAR Student's Pass"),
                ("Apr 14", "Freshmen orientation & MRT student concession setup"),
            ],
            visa_lead_time="6-10 weeks for ICA SOLAR Student's Pass approval.",
        ),
    ),
    Institution(
        id="inst-kr-gumi-meister",
        name="Gumi Electronic Meister College (High-Tech Academy)",
        country_code="KR",
        city="Gumi",
        grade_track=GradeTrack.POST_9TH,
        pathway_type="Korean Meister Specialized Technical College",
        credential="Meister Technical Diploma",
        duration_years=3.0,
        instruction_languages=["Korean", "English"],
        offered_major_ids=[
            "software_engineering_ai",
            "robotics_mechatronics",
            "cybersecurity_networks",
            "mechanical_aerospace_eng",
            "entrepreneurship_product_mgmt",
        ],
        campus_activities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.GAMING_ESPORTS,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.SPORTS_ATHLETICS,
            ActivityId.MAKER_CULINARY,
        ],
        lifestyle_tags=[
            LifestyleTag.CAMPUS_TOWN,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(2400, 800, 3200, 1100, 550),
        scholarship_note=(
            "Korean government Meister subsidy waives most tuition and dorm fees with "
            "Samsung/LG partner pipelines."
        ),
        part_time_work_note="Paid corporate co-op apprenticeships integrated into Year 3.",
        official_url="https://www.gumi.hs.kr",
        summary=(
            "Government-backed Korean Meister boarding academy training post-9th students in "
            "embedded electronics, robotics, software, and smart manufacturing."
        ),
        schedule=_sched(
            admissions_process=(
                "Aptitude screening, math/logic test, and technical motivation interview."
            ),
            credit_and_study_system=(
                "3-year residential high-tech curriculum aligned with National Competency "
                "Standards (NCS) and robotics certifications."
            ),
            attendance_and_grading=(
                "Strict residential attendance; practical lab mastery plus 9-level achievement "
                "grading."
            ),
            academic_prerequisites="9th-grade graduation with strong STEM interest.",
            standardized_exams="School practical aptitude and logic assessment.",
            language_requirement="TOPIK 2-3 (Year-1 intensive Korean support provided).",
            portfolio_or_interview="Mandatory technical aptitude interview.",
            age_and_guardian_rule=(
                "Post-9th minor rule: minimum age 15; requires notarized parental consent, "
                "dormitory housemaster guardianship, and mandatory 3-year campus boarding."
            ),
            academic_calendar="March to February (Spring: Mar-Jul, Fall: Sep-Feb).",
            typical_class_hours="32-36 hours/week including dedicated evening lab sessions.",
            daily_blocks=[
                ("08:30-12:15", "Core STEM, Electronics & Coding Theory"),
                ("13:15-16:30", "Mechatronics, PCB & Embedded Software Labs"),
                ("16:45-18:30", "Robotics / Esports / Athletics Club"),
                ("18:30-19:30", "Campus Cafeteria Dinner"),
                ("19:30-21:30", "Supervised Lab Practice & Korean Study"),
            ],
            milestones=[
                ("Sep-Oct", "International & Meister screening application"),
                ("Nov", "Practical aptitude evaluation & interview"),
                ("Dec-Jan", "Certificate of Admission & D-4/D-2 visa issuance"),
                ("Mar 02", "Spring term opening & dormitory check-in"),
            ],
            visa_lead_time="8-12 weeks for Certificate of Admission and Korean student visa.",
        ),
    ),
    Institution(
        id="inst-fr-lycee-paul-augier",
        name="Lycee & Ecole Hoteliere et Technologique de Nice (Paul Augier)",
        country_code="FR",
        city="Nice",
        grade_track=GradeTrack.POST_9TH,
        pathway_type="French Lycee Technologique + BTS Hospitality & Business",
        credential="Baccalaureat Technologique + BTS Option",
        duration_years=3.0,
        instruction_languages=["French", "English"],
        offered_major_ids=[
            "culinary_hospitality_mgmt",
            "international_business_mgmt",
            "modern_languages_linguistics",
            "entrepreneurship_product_mgmt",
            "media_film_graphic_arts",
        ],
        campus_activities=[
            ActivityId.MAKER_CULINARY,
            ActivityId.OUTDOOR_TRAVEL,
            ActivityId.MUSIC_THEATER,
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.VOLUNTEERING_COMMUNITY,
        ],
        lifestyle_tags=[
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        annual_cost_usd=_usd_cost(1600, 950, 3800, 1450, 650),
        scholarship_note=(
            "Public French lycee charges near-zero tuition with paid French Riviera culinary "
            "and hotel internships from Year 2."
        ),
        part_time_work_note=(
            "Paid curriculum hospitality stages and seasonal contracts with parental sign-off."
        ),
        official_url="https://www.lycee-paul-augier.com",
        summary=(
            "Prestigious French Riviera public hospitality, culinary, and business lycee "
            "preparing post-9th students for Baccalaureat and BTS credentials."
        ),
        schedule=_sched(
            admissions_process=(
                "Campus France / Rectorat dossier submission with transcripts and hospitality "
                "motivation interview."
            ),
            credit_and_study_system=(
                "Seconde to Terminale STHR/STMG tracks blending academics with live teaching "
                "kitchens and hotel suites."
            ),
            attendance_and_grading=(
                "Mandatory lab and class attendance; French 0-20 grading scale (10+ pass)."
            ),
            academic_prerequisites="9th-grade Brevet equivalent with solid language skills.",
            standardized_exams="No SAT required.",
            language_requirement="French B1 plus English B1.",
            portfolio_or_interview="Motivation dossier and online hospitality interview.",
            age_and_guardian_rule=(
                "Post-9th minor rule: minimum age 15; requires parental authorization, a "
                "French adult garant, and supervised internat boarding or Nice host family."
            ),
            academic_calendar="September to June (French national school zones).",
            typical_class_hours="30-34 hours/week including culinary/hotel service labs.",
            daily_blocks=[
                ("08:00-12:00", "Business, Languages, Food Science & Humanities"),
                ("13:00-17:00", "Teaching Kitchen, Hotel Ops, or Media Workshop"),
                ("17:15-18:45", "Mediterranean Outdoor Club & Theater"),
                ("19:30-21:00", "Internat Dinner & Guided Study"),
            ],
            milestones=[
                ("Jan-Mar", "Rectorat / international dossier submission"),
                ("Apr", "Hospitality interview & French placement check"),
                ("May-Jul", "Garant notarization & VLS-TS Etudiant visa"),
                ("Sep 02", "La Rentree onboarding in Nice"),
            ],
            visa_lead_time="8-12 weeks for Campus France clearance and VLS-TS visa.",
        ),
    ),
    Institution(
        id="inst-ch-ehl-passugg",
        name="EHL Hospitality & Vocational Academy Passugg",
        country_code="CH",
        city="Passugg / Chur",
        grade_track=GradeTrack.POST_9TH,
        pathway_type="Swiss Federal VET / Hospitality & Business Pre-College",
        credential="Swiss VET Diploma + EHL Pathway",
        duration_years=3.0,
        instruction_languages=["English", "German"],
        offered_major_ids=[
            "culinary_hospitality_mgmt",
            "international_business_mgmt",
            "entrepreneurship_product_mgmt",
            "economics_fintech",
            "modern_languages_linguistics",
        ],
        campus_activities=[
            ActivityId.MAKER_CULINARY,
            ActivityId.OUTDOOR_TRAVEL,
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.STUDENT_LEADERSHIP,
            ActivityId.SPORTS_ATHLETICS,
        ],
        lifestyle_tags=[
            LifestyleTag.CAMPUS_TOWN,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.ENGLISH_FRIENDLY,
        ],
        annual_cost_usd=_usd_cost(29500, 1500, 5600, 1900, 1050),
        scholarship_note=(
            "Mandatory paid Swiss internships (~CHF 2,300/month gross for 6-12 months) "
            "substantially offset net cost."
        ),
        part_time_work_note="Paid Swiss hospitality industry internships built into schedule.",
        official_url="https://www.ehl.edu/en/passugg-campus",
        summary=(
            "World-renowned Swiss alpine hospitality and business academy offering post-9th "
            "boarding education with paid industry placements and EHL Bachelor progression."
        ),
        schedule=_sched(
            admissions_process=(
                "Holistic online application, motivation video, and admissions interview."
            ),
            credit_and_study_system=(
                "Alternating alpine hotel-school semesters and paid 6-month Swiss industry "
                "internships."
            ),
            attendance_and_grading=(
                "Professional dress and attendance standards; Swiss 1.0-6.0 grading (4.0 pass)."
            ),
            academic_prerequisites="9th/10th grade completion with strong interpersonal maturity.",
            standardized_exams="No SAT required.",
            language_requirement="IELTS 5.5-6.0 (English track) or German B1.",
            portfolio_or_interview="Mandatory motivation video and live interview.",
            age_and_guardian_rule=(
                "Post-9th minor rule: minimum age 15-16; requires notarized parental consent, "
                "Swiss school guardianship under 18, and supervised Passugg campus boarding."
            ),
            academic_calendar="February and September intakes.",
            typical_class_hours="32 hours/week of management seminars and culinary/service labs.",
            daily_blocks=[
                ("08:00-12:00", "Hospitality Operations, Finance & Languages"),
                ("13:15-16:30", "Culinary Lab, Guest Service & Entrepreneurship"),
                ("16:45-18:30", "Alpine Hiking, Skiing, or Student Leadership"),
                ("18:30-19:45", "Campus Dining Hall Dinner"),
                ("20:00-21:30", "Boarding Study & Career Coaching"),
            ],
            milestones=[
                ("Oct / Apr", "Application submission for Feb or Sep intake"),
                ("Nov / May", "Motivation interview & offer confirmation"),
                ("Dec / Jun", "Cantonal B Permit & D Visa filing"),
                ("Feb / Sep", "Passugg campus arrival & uniform fitting"),
            ],
            visa_lead_time="12-16 weeks for Swiss Cantonal B Permit and National D Visa.",
        ),
    ),
    Institution(
        id="inst-ie-ballyfermot-fe",
        name="Ballyfermot College of Further Education (BCFE)",
        country_code="IE",
        city="Dublin",
        grade_track=GradeTrack.POST_9TH,
        pathway_type="Irish Further Education (QQI Level 5/6 & HND)",
        credential="QQI Level 5/6 + Higher National Diploma",
        duration_years=2.0,
        instruction_languages=["English"],
        offered_major_ids=[
            "media_film_graphic_arts",
            "ux_digital_product_design",
            "software_engineering_ai",
            "sports_science_kinesiology",
            "international_business_mgmt",
            "modern_languages_linguistics",
        ],
        campus_activities=[
            ActivityId.ART_MEDIA,
            ActivityId.MUSIC_THEATER,
            ActivityId.GAMING_ESPORTS,
            ActivityId.SPORTS_ATHLETICS,
            ActivityId.ROBOTICS_CODING,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        annual_cost_usd=_usd_cost(5800, 1200, 4100, 1550, 750),
        scholarship_note=(
            "Affordable Irish PLC/HND tuition with direct degree progression into Trinity, "
            "DCU, and UK creative universities."
        ),
        part_time_work_note="Stamp 2 allows 20 hrs/wk during term and 40 hrs/wk on holidays (16+).",
        official_url="https://www.bcfe.ie",
        summary=(
            "Dublin's acclaimed creative media, animation, computing, and business Further "
            "Education college with direct progression to Irish and UK degrees."
        ),
        schedule=_sched(
            admissions_process=(
                "Direct online application followed by digital portfolio review and interview."
            ),
            credit_and_study_system=(
                "Modular QQI Level 5/6 and Pearson HND studio projects across two academic years."
            ),
            attendance_and_grading=(
                "85%+ studio attendance; Distinction/Merit/Pass continuous assessment."
            ),
            academic_prerequisites="Junior Cycle / 9th-10th completion with creative interest.",
            standardized_exams="No SAT required.",
            language_requirement="IELTS 5.5 overall.",
            portfolio_or_interview="Digital creative portfolio and interview required.",
            age_and_guardian_rule=(
                "Post-9th minor rule: minimum age 16; requires parental guardian agreement and "
                "vetted Irish host-family placement for students under 18."
            ),
            academic_calendar="September to May (two terms).",
            typical_class_hours="22-26 studio and seminar hours/week.",
            daily_blocks=[
                ("09:15-12:30", "Animation, Media, Coding, or Business Studio"),
                ("13:30-16:15", "Production Workshops & Portfolio Critiques"),
                ("16:30-18:15", "Music, Esports, or Athletics Clubs"),
                ("19:00-21:00", "Host Family Dinner & Project Refinement"),
            ],
            milestones=[
                ("Jan-Mar", "Online application & portfolio upload"),
                ("Apr", "Interviews & conditional seat offers"),
                ("Jun", "Irish host-family match & Stamp 2 visa filing"),
                ("Sep 15", "Dublin induction & studio orientation"),
            ],
            visa_lead_time="8-12 weeks for Irish D-Study Visa.",
        ),
    ),
    Institution(
        id="inst-cz-smichov-sps",
        name="Smichov Secondary Technical School & Gymnasium (SSPS Prague)",
        country_code="CZ",
        city="Prague",
        grade_track=GradeTrack.POST_9TH,
        pathway_type="Czech Technical Lyceum & IT College (Post-9th)",
        credential="Maturita + IT/Cybersecurity Diploma",
        duration_years=4.0,
        instruction_languages=["Czech", "English"],
        offered_major_ids=[
            "software_engineering_ai",
            "cybersecurity_networks",
            "data_science_analytics",
            "robotics_mechatronics",
            "ux_digital_product_design",
        ],
        campus_activities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.GAMING_ESPORTS,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.STUDENT_LEADERSHIP,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(1400, 550, 2700, 1050, 500),
        scholarship_note=(
            "Public Prague technical school is tuition-free in Czech and operates Central "
            "Europe's top student cybersecurity range."
        ),
        part_time_work_note="Paid IT internships with Prague tech companies in Years 3-4.",
        official_url="https://www.ssps.cz",
        summary=(
            "Prague's premier post-9th IT and cybersecurity technical school featuring "
            "student-run cyber ranges, robotics labs, and Maturita university access."
        ),
        schedule=_sched(
            admissions_process=(
                "Unified Math and Language entrance exam plus a student technical project "
                "interview."
            ),
            credit_and_study_system=(
                "4-year Czech Maturita program paired with Cisco Networking and Cyber Labs."
            ),
            attendance_and_grading=(
                "Compulsory school attendance; Czech 1 (best) to 5 grading scale."
            ),
            academic_prerequisites="9th-grade elementary school completion with strong Math.",
            standardized_exams="Czech unified Math/Language test + school IT logic screening.",
            language_requirement="Czech A2/B1 (with prep support) plus English B1.",
            portfolio_or_interview="Mini coding or cyber project conversation during interview.",
            age_and_guardian_rule=(
                "Post-9th minor rule: minimum age 14-15; requires notarized parental consent, "
                "a Prague adult guardian, and supervised Domov mladeze youth dorm."
            ),
            academic_calendar="September to June (two semesters).",
            typical_class_hours="30-33 hours/week across general subjects and IT labs.",
            daily_blocks=[
                ("08:00-12:30", "Mathematics, CS Theory, Physics & Languages"),
                ("13:15-15:30", "Cybersecurity Range, Networks & Software Lab"),
                ("15:45-17:45", "Esports, CTF Hacking & Startup Incubator"),
                ("18:30-20:30", "Domov Mladeze Dinner & Study"),
            ],
            milestones=[
                ("Feb 20", "Application deadline for Czech secondary round"),
                ("Apr", "Entrance tests & IT interview"),
                ("May-Jul", "Guardian notarization & Czech student visa filing"),
                ("Sep 01", "Prague opening day & ISIC transit pass pickup"),
            ],
            visa_lead_time="10-14 weeks for Czech Long-Term Student Visa.",
        ),
    ),
    Institution(
        id="inst-pl-technikum-krakow",
        name="Technikum Lacznosci Nr 14 in Krakow (IT & Electronics College)",
        country_code="PL",
        city="Krakow",
        grade_track=GradeTrack.POST_9TH,
        pathway_type="Polish 5-Year Technikum (Matura + Vocational)",
        credential="Polish Matura + State Technik Diploma",
        duration_years=5.0,
        instruction_languages=["Polish", "English"],
        offered_major_ids=[
            "software_engineering_ai",
            "robotics_mechatronics",
            "cybersecurity_networks",
            "data_science_analytics",
            "mechanical_aerospace_eng",
        ],
        campus_activities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.GAMING_ESPORTS,
            ActivityId.SPORTS_ATHLETICS,
            ActivityId.MAKER_CULINARY,
        ],
        lifestyle_tags=[
            LifestyleTag.CAMPUS_TOWN,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(1200, 500, 2500, 950, 450),
        scholarship_note=(
            "Public Polish Technikum waives tuition for EU/Polish Card holders; Erasmus+ "
            "funded European IT internships."
        ),
        part_time_work_note="Includes 4-week Erasmus+ or domestic IT internships in Years 3-4.",
        official_url="https://tl.krakow.pl",
        summary=(
            "Top-ranked Polish post-9th IT and electronics Technikum in Krakow awarding both "
            "a university-entrance Matura and a state Technik engineering credential."
        ),
        schedule=_sched(
            admissions_process=(
                "Grade conversion of 8th/9th-grade transcripts, Math/CS screening, and talk."
            ),
            credit_and_study_system=(
                "5-year dual track combining general Matura subjects with state vocational IT "
                "and electronics exams."
            ),
            attendance_and_grading=(
                "Compulsory attendance; Polish 1-6 grading scale (2+ pass) with state certs."
            ),
            academic_prerequisites="8th/9th grade completion with strong Mathematics and IT.",
            standardized_exams="No SAT required.",
            language_requirement="Polish B1 plus English B1.",
            portfolio_or_interview="Short technical aptitude conversation.",
            age_and_guardian_rule=(
                "Post-9th minor rule: minimum age 14-15; requires notarized parental consent, "
                "a Polish adult guardian, and supervised Krakow Internat boarding."
            ),
            academic_calendar="September to June.",
            typical_class_hours="30-34 hours/week across STEM theory and hardware/IT labs.",
            daily_blocks=[
                ("08:00-12:30", "Mathematics, Physics, Polish & English"),
                ("13:00-15:30", "Programming, Networking & Electronics Labs"),
                ("16:00-18:00", "Olympiad Prep, Robotics & Sports"),
                ("18:30-20:30", "Internat Dinner & Guided Study"),
            ],
            milestones=[
                ("May-Jun", "Application & transcript evaluation"),
                ("Jul", "Admission results & Internat boarding reservation"),
                ("Jul-Aug", "Polish Type D visa & guardian paperwork"),
                ("Sep 01", "Academic year opening in Krakow"),
            ],
            visa_lead_time="8-12 weeks for Polish Type D Student Visa.",
        ),
    ),
    # --- TRACK 2: 19 post-11th Institutions (covering all 14 countries) ---
    Institution(
        id="inst-us-purdue",
        name="Purdue University (West Lafayette)",
        country_code="US",
        city="West Lafayette, IN",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="US Public Research University (Direct 4-Yr Bachelor)",
        credential="BSc / BEng",
        duration_years=4.0,
        instruction_languages=["English"],
        offered_major_ids=[
            "software_engineering_ai",
            "robotics_mechatronics",
            "data_science_analytics",
            "cybersecurity_networks",
            "mechanical_aerospace_eng",
            "biomedical_engineering",
            "economics_fintech",
        ],
        campus_activities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.SPORTS_ATHLETICS,
            ActivityId.GAMING_ESPORTS,
        ],
        lifestyle_tags=[
            LifestyleTag.CAMPUS_TOWN,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(31100, 1600, 5400, 1500, 900),
        scholarship_note=(
            "Merit awards ($10,000-$16,000/yr) plus paid 3-term Co-Op engineering rotations."
        ),
        part_time_work_note="20 hrs/wk on-campus F-1 employment plus paid Co-Op CPT terms.",
        official_url="https://www.purdue.edu",
        summary=(
            "Top-10 US public engineering and computer science powerhouse with frozen base "
            "tuition and structured paid Co-Op industry rotations."
        ),
        schedule=_sched(
            admissions_process=(
                "Common App holistic review of secondary GPA, rigor, essays, and test scores."
            ),
            credit_and_study_system=(
                "120-128 US credits over 4 years starting with First-Year Engineering."
            ),
            attendance_and_grading="A-F 4.0 GPA scale with lab attendance and weekly problem sets.",
            academic_prerequisites=(
                "Completed secondary diploma with Pre-Calculus/Calculus, Physics, and Chemistry."
            ),
            standardized_exams="SAT or ACT expected for competitive STEM admission.",
            language_requirement="TOEFL iBT 88+ or IELTS 6.5+ (no subscore below 6.0).",
            portfolio_or_interview="Supplemental essays; no portfolio required.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: direct entry for 12-year diplomas and strong 11-year "
                "national secondary certificates; under-18s reside in campus dorms with "
                "parental consent."
            ),
            academic_calendar="August-December (Fall) and January-May (Spring).",
            typical_class_hours="15-18 lecture/lab hours/week plus 25+ hours problem sets.",
            daily_blocks=[
                ("08:30-11:30", "Calculus, Physics & Engineering Lectures"),
                ("12:30-14:30", "Computing / Robotics Lab Session"),
                ("15:00-17:00", "Recitation, TA Help & Project Teams"),
                ("18:00-19:00", "Dining Court Dinner & Intramurals"),
                ("19:30-22:00", "Library / Co-Op Prep & Problem Sets"),
            ],
            milestones=[
                ("Nov 01", "Early Action deadline (priority for CS/Engineering)"),
                ("Jan 15", "Regular Decision deadline"),
                ("Mar 15", "Admission & merit scholarship release"),
                ("May 01", "Enrollment deposit, I-20 & F-1 visa filing"),
            ],
            visa_lead_time="10-14 weeks for I-20 issuance and US F-1 visa.",
        ),
    ),
    Institution(
        id="inst-us-asu",
        name="Arizona State University (Tempe)",
        country_code="US",
        city="Tempe, AZ",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="US Public Metropolitan Research University",
        credential="BSc / BA / BFA",
        duration_years=4.0,
        instruction_languages=["English"],
        offered_major_ids=[
            "software_engineering_ai",
            "data_science_analytics",
            "architecture_civil_eng",
            "entrepreneurship_product_mgmt",
            "ux_digital_product_design",
            "culinary_hospitality_mgmt",
            "sports_science_kinesiology",
            "environmental_earth_science",
        ],
        campus_activities=[
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.ROBOTICS_CODING,
            ActivityId.SPORTS_ATHLETICS,
            ActivityId.ART_MEDIA,
            ActivityId.OUTDOOR_TRAVEL,
            ActivityId.GAMING_ESPORTS,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(35400, 1700, 5200, 1700, 900),
        scholarship_note=(
            "New American University Scholarships ($8,000-$16,500/yr) automatically evaluated "
            "upon application."
        ),
        part_time_work_note="20 hrs/wk on-campus F-1 plus Phoenix metro CPT internships.",
        official_url="https://www.asu.edu",
        summary=(
            "Innovative, sunny US research university excelling in software, design, "
            "entrepreneurship, sustainability, and interdisciplinary flexibility."
        ),
        schedule=_sched(
            admissions_process=(
                "Rolling Common App or ASU portal admission based on secondary GPA and "
                "competency coursework."
            ),
            credit_and_study_system="120 credits across 15-week or accelerated 7.5-week sessions.",
            attendance_and_grading="A-F 4.0 GPA scale with continuous projects and labs.",
            academic_prerequisites="Secondary diploma with 3.0+ GPA equivalent.",
            standardized_exams="SAT/ACT optional for admission.",
            language_requirement="TOEFL 61-79 or IELTS 6.0-6.5 depending on college.",
            portfolio_or_interview="Design/Architecture portfolio required for select studios.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: direct entry for 12-year and accredited 11-year "
                "secondary diplomas (or 1-year ASU Global Launch bridge if needed)."
            ),
            academic_calendar="August-December and January-May.",
            typical_class_hours="15-17 class hours/week.",
            daily_blocks=[
                ("09:00-12:00", "Major Core Lectures & Design/Code Studios"),
                ("13:00-15:30", "Startup Lab, Hospitality Ops, or GIS Fieldwork"),
                ("16:00-18:00", "Sun Devil Fitness, Esports, or Entrepreneurship"),
                ("19:00-21:30", "Evening Study & Project Collaboration"),
            ],
            milestones=[
                ("Nov 01", "Priority scholarship application deadline"),
                ("Feb 01", "Regular international application target"),
                ("Apr", "Financial guarantee & I-20 issuance"),
                ("Aug 18", "Tempe campus orientation & classes begin"),
            ],
            visa_lead_time="8-12 weeks for I-20 and US F-1 visa.",
        ),
    ),
    Institution(
        id="inst-gb-ucl",
        name="University College London (UCL)",
        country_code="GB",
        city="London",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="UK Research University (+ International Foundation Year)",
        credential="BSc / MEng / BA (Hons)",
        duration_years=3.5,
        instruction_languages=["English"],
        offered_major_ids=[
            "software_engineering_ai",
            "biomedical_engineering",
            "biotechnology_life_sciences",
            "medicine_premed_health",
            "psychology_cognitive_science",
            "economics_fintech",
            "law_international_relations",
            "architecture_civil_eng",
        ],
        campus_activities=[
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.DEBATE_MUN,
            ActivityId.VOLUNTEERING_COMMUNITY,
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.STUDENT_LEADERSHIP,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
        ],
        annual_cost_usd=_usd_cost(43500, 2100, 5200, 2200, 950),
        scholarship_note=(
            "UCL Global Undergraduate Scholarships (full or partial tuition) for high-merit "
            "international applicants."
        ),
        part_time_work_note="Up to 20 hrs/week term-time and full-time vacations on Student Route.",
        official_url="https://www.ucl.ac.uk",
        summary=(
            "World top-10 central London university offering both direct-entry degrees and "
            "the 1-year Undergraduate Preparatory Certificate (UPC) for 11-year graduates."
        ),
        schedule=_sched(
            admissions_process=(
                "UCAS centralized application (5 choices) or direct UCL UPC Foundation "
                "portal with entrance test."
            ),
            credit_and_study_system=(
                "120 UK credits per year (360 total for BSc/BA) plus optional 1-yr UPC bridge."
            ),
            attendance_and_grading="UK Honours degree classes (First, 2:1, 2:2, Third).",
            academic_prerequisites=(
                "A-Levels/IB/12-yr diploma for direct entry, or top 11-year grades for UPC."
            ),
            standardized_exams="UCAT for Medicine, LNAT for Law, or UCL UPC entrance test.",
            language_requirement="IELTS 6.5-7.5 depending on degree program.",
            portfolio_or_interview="Architecture portfolio and UPC/Medicine interviews.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: 11-year national graduates complete UCL's 1-year "
                "Undergraduate Preparatory Certificate (UPC) foundation before the 3-year "
                "degree; under-18s require a UK guardian."
            ),
            academic_calendar="Late September to June across three terms.",
            typical_class_hours="16-20 lecture/tutorial hours/week plus independent reading.",
            daily_blocks=[
                ("09:00-12:00", "Bloomsbury Lectures & Wet/CS Labs"),
                ("13:00-15:30", "Small-Group Tutorials & Library Research"),
                ("16:00-18:30", "Student Union Societies, MUN & Volunteering"),
                ("19:00-21:30", "Halls Dinner & Essay / Problem Prep"),
            ],
            milestones=[
                ("Oct 15", "UCAS Medicine deadline"),
                ("Jan 29", "UCAS equal-consideration & UPC early deadline"),
                ("Apr-May", "Offers, scholarships & CAS issuance"),
                ("Sep 22", "Freshers' Week in Bloomsbury"),
            ],
            visa_lead_time="8-12 weeks for CAS and UK Student Route visa.",
        ),
    ),
    Institution(
        id="inst-gb-ual",
        name="University of the Arts London (UAL)",
        country_code="GB",
        city="London",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="UK Specialist Arts & Design University (+ Foundation)",
        credential="BA (Hons) Design / Media",
        duration_years=3.5,
        instruction_languages=["English"],
        offered_major_ids=[
            "ux_digital_product_design",
            "media_film_graphic_arts",
            "architecture_civil_eng",
            "entrepreneurship_product_mgmt",
            "modern_languages_linguistics",
        ],
        campus_activities=[
            ActivityId.ART_MEDIA,
            ActivityId.MUSIC_THEATER,
            ActivityId.MAKER_CULINARY,
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.OUTDOOR_TRAVEL,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
        ],
        annual_cost_usd=_usd_cost(36800, 2100, 5000, 2200, 1100),
        scholarship_note=(
            "UAL International bursaries and Foundation scholarships up to GBP 7,000."
        ),
        part_time_work_note="20 hrs/wk term-time plus London creative industry freelance network.",
        official_url="https://www.arts.ac.uk",
        summary=(
            "Europe's top specialist art, UX, fashion, film, and animation university with "
            "an integrated 1-year Foundation Diploma for 11-year school graduates."
        ),
        schedule=_sched(
            admissions_process="UCAS or direct UAL portal with curated 15-20 page portfolio.",
            credit_and_study_system=(
                "Studio-led 120-credit/year BA (Hons) preceded by 1-year Art & Design "
                "Foundation where needed."
            ),
            attendance_and_grading="Studio critiques, sketchbook documentation, and exhibitions.",
            academic_prerequisites="12-yr diploma or 11-yr certificate + UAL Foundation Diploma.",
            standardized_exams="No SAT required.",
            language_requirement="IELTS 6.0-6.5 overall.",
            portfolio_or_interview="Mandatory 15-20 page digital creative portfolio + interview.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: 11-year graduates complete UAL's 1-year Foundation "
                "Diploma in Art & Design before BA Year 1; under-18s need a UK guardian."
            ),
            academic_calendar="September to June.",
            typical_class_hours="18-24 studio and workshop hours/week.",
            daily_blocks=[
                ("09:30-13:00", "Studio Practice, 3D/UX Lab & Critiques"),
                ("14:00-17:00", "Digital Fabrication, Film Edit, or Contextual Studies"),
                ("17:30-19:30", "Gallery Openings, Music & Creative Mixers"),
                ("20:00-22:00", "Sketchbook & Portfolio Production"),
            ],
            milestones=[
                ("Jan 29", "UCAS & Foundation priority deadline"),
                ("Feb-Mar", "Digital portfolio review & online interview"),
                ("May", "Unconditional offer & London halls booking"),
                ("Sep 20", "Studio induction across UAL colleges"),
            ],
            visa_lead_time="8-12 weeks for CAS and UK Student Route visa.",
        ),
    ),
    Institution(
        id="inst-de-tum",
        name="Technical University of Munich (TUM)",
        country_code="DE",
        city="Munich",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="German Public Technical University (+ Studienkolleg)",
        credential="Bachelor of Science (BSc)",
        duration_years=3.5,
        instruction_languages=["German", "English"],
        offered_major_ids=[
            "software_engineering_ai",
            "robotics_mechatronics",
            "data_science_analytics",
            "mechanical_aerospace_eng",
            "architecture_civil_eng",
            "biomedical_engineering",
            "economics_fintech",
        ],
        campus_activities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.OUTDOOR_TRAVEL,
            ActivityId.SPORTS_ATHLETICS,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.TECH_HUB,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        annual_cost_usd=_usd_cost(4800, 1000, 4200, 1600, 750),
        scholarship_note=(
            "Low public fees plus merit tuition waivers for high-achieving international "
            "applicants."
        ),
        part_time_work_note=(
            "140 full / 280 half days/yr with thriving Munich Werkstudent engineering jobs."
        ),
        official_url="https://www.tum.de/en/",
        summary=(
            "Germany's #1 technical university in Munich offering elite engineering, CS, and "
            "management degrees with Studienkolleg T-Course bridge for 11-year graduates."
        ),
        schedule=_sched(
            admissions_process=(
                "uni-assist VPD credential evaluation plus TUMonline aptitude assessment."
            ),
            credit_and_study_system="180 ECTS over 6 semesters (+2 semesters if Studienkolleg).",
            attendance_and_grading="German 1.0-5.0 grading with Year-1 GOP milestone exams.",
            academic_prerequisites="Abitur/12-yr diploma or 11-yr + Studienkolleg T-Course.",
            standardized_exams="TestAS recommended for non-EU applicants.",
            language_requirement="German C1 (DSH-2/TestDaF) or IELTS 6.5 for English tracks.",
            portfolio_or_interview="Aptitude interview for top tracks; Architecture portfolio.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: 11-year graduates complete a 1-year Studienkolleg "
                "T-Course (Feststellungsprüfung) before direct BSc enrollment."
            ),
            academic_calendar="Winter (Oct-Mar) and Summer (Apr-Sep) semesters.",
            typical_class_hours="22-26 lecture and lab hours/week.",
            daily_blocks=[
                ("08:30-12:00", "Higher Math, Mechanics & Algorithms Lectures"),
                ("12:15-13:15", "Mensa Campus Lunch"),
                ("13:30-16:30", "Engineering Labs, Tutorials & TUMja Projects"),
                ("17:00-19:00", "UnternehmerTUM Startup Hub & Robotics"),
                ("19:30-22:00", "Problem Sets & Exam Preparation"),
            ],
            milestones=[
                ("Mar-May", "uni-assist VPD document verification"),
                ("May 15-Jul 15", "TUMonline Winter application window"),
                ("Jul-Aug", "Aptitude interview & Munich dorm/WG hunt"),
                ("Oct 15", "Winter semester lectures begin"),
            ],
            visa_lead_time="10-16 weeks for German National D Visa and Sperrkonto.",
        ),
    ),
    Institution(
        id="inst-de-fu-berlin",
        name="Freie Universitat Berlin",
        country_code="DE",
        city="Berlin",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="German Comprehensive Public University (+ Studienkolleg)",
        credential="BSc / BA",
        duration_years=3.5,
        instruction_languages=["German", "English"],
        offered_major_ids=[
            "biotechnology_life_sciences",
            "medicine_premed_health",
            "psychology_cognitive_science",
            "law_international_relations",
            "environmental_earth_science",
            "modern_languages_linguistics",
        ],
        campus_activities=[
            ActivityId.DEBATE_MUN,
            ActivityId.VOLUNTEERING_COMMUNITY,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.MUSIC_THEATER,
            ActivityId.ART_MEDIA,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        annual_cost_usd=_usd_cost(720, 900, 3800, 1600, 700),
        scholarship_note=(
            "Zero tuition fees—the ~EUR 315/semester contribution includes a Berlin public "
            "transit ticket."
        ),
        part_time_work_note="140 full / 280 half days/yr plus Berlin HiWi research & NGO roles.",
        official_url="https://www.fu-berlin.de/en/",
        summary=(
            "Tuition-free Berlin Excellence University strong in biology, psychology, law, "
            "earth sciences, and languages with an on-campus Studienkolleg."
        ),
        schedule=_sched(
            admissions_process="uni-assist VPD verification and Numerus Clausus (NC) ranking.",
            credit_and_study_system="180 ECTS over 3 years (+1 yr Studienkolleg if 11-yr).",
            attendance_and_grading="Seminar attendance, term papers, and German 1.0-5.0 exams.",
            academic_prerequisites="Abitur/12-yr or 11-yr + FU Berlin Studienkolleg M/G Course.",
            standardized_exams="TestAS optional for international ranking.",
            language_requirement="DSH-2 / TestDaF 4x4 for German tracks or IELTS 6.5.",
            portfolio_or_interview="No portfolio required.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: 11-year graduates complete the 1-year FU Berlin "
                "Studienkolleg (M-Course for Bio/Health, G-Course for Law/Social) prior to BSc."
            ),
            academic_calendar="Winter (Oct-Mar) and Summer (Apr-Sep).",
            typical_class_hours="18-22 seminar and lab hours/week.",
            daily_blocks=[
                ("09:00-12:00", "Dahlem Campus Seminars & Bio/Psych Labs"),
                ("13:00-16:00", "Research Colloquia & Language Tutorials"),
                ("16:30-18:30", "MUN, Campus Theater & Community Outreach"),
                ("19:00-21:30", "Philologische Bibliothek Reading & Essays"),
            ],
            milestones=[
                ("Apr-May", "uni-assist application for Winter / Studienkolleg"),
                ("Jun 01-Jul 15", "NC selection & Studienkolleg entrance exam"),
                ("Aug", "Enrollment & Berlin semester ticket activation"),
                ("Oct 14", "Winter semester orientation"),
            ],
            visa_lead_time="10-16 weeks for German National D Visa.",
        ),
    ),
    Institution(
        id="inst-ca-utoronto",
        name="University of Toronto",
        country_code="CA",
        city="Toronto, ON",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="Canadian Public Research University",
        credential="Honours BSc / BA / BCom",
        duration_years=4.0,
        instruction_languages=["English"],
        offered_major_ids=[
            "software_engineering_ai",
            "data_science_analytics",
            "biomedical_engineering",
            "biotechnology_life_sciences",
            "medicine_premed_health",
            "psychology_cognitive_science",
            "economics_fintech",
            "law_international_relations",
        ],
        campus_activities=[
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.ROBOTICS_CODING,
            ActivityId.DEBATE_MUN,
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.STUDENT_LEADERSHIP,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(45800, 1500, 5100, 1700, 900),
        scholarship_note=(
            "Lester B. Pearson full-ride and International Scholar awards plus paid 12-16 "
            "month PEY Co-Op."
        ),
        part_time_work_note="24 hrs/wk off-campus plus full-time paid PEY Co-Op work year.",
        official_url="https://www.utoronto.ca",
        summary=(
            "Canada's top research university in downtown Toronto offering elite AI, life "
            "sciences, commerce, and pre-med pathways with paid PEY Co-Op."
        ),
        schedule=_sched(
            admissions_process="OUAC 105 application plus college preference & supp profile.",
            credit_and_study_system=(
                "20.0 full-year credits over 4 years; POSt specialization Yr 2."
            ),
            attendance_and_grading="4.0 GPA scale across lectures, labs, and tutorials.",
            academic_prerequisites="Senior secondary diploma with Calculus and sciences.",
            standardized_exams="SAT/ACT optional.",
            language_requirement="IELTS 6.5 (no band < 6.0) or TOEFL 89+.",
            portfolio_or_interview="Online video/written profile for Engineering and Rotman.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: direct entry for 12-year and top 11-year national "
                "secondary diplomas, or via U of T International Foundation Program (IFP)."
            ),
            academic_calendar="September-April (Fall/Winter) plus optional Summer.",
            typical_class_hours="16-20 class/lab hours/week.",
            daily_blocks=[
                ("09:00-12:00", "Convocation Hall Lectures & Science Labs"),
                ("13:00-16:00", "Small Tutorials & Engineering Design Studio"),
                ("16:30-18:30", "Hart House Debate, AI Clubs & Athletics"),
                ("19:00-22:00", "Robarts Library Study & Problem Sets"),
            ],
            milestones=[
                ("Nov 07", "Recommended Early Consideration deadline"),
                ("Jan 15", "Final international OUAC application deadline"),
                ("Feb-Apr", "Rolling admission & scholarship offers"),
                ("Sep 03", "College residence move-in & orientation"),
            ],
            visa_lead_time="10-14 weeks for Canadian Study Permit and PAL.",
        ),
    ),
    Institution(
        id="inst-ca-ubc",
        name="University of British Columbia (UBC Vancouver)",
        country_code="CA",
        city="Vancouver, BC",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="Canadian Public Research University",
        credential="BSc / BA / BKin / BEng",
        duration_years=4.0,
        instruction_languages=["English"],
        offered_major_ids=[
            "software_engineering_ai",
            "mechanical_aerospace_eng",
            "environmental_earth_science",
            "sports_science_kinesiology",
            "international_business_mgmt",
            "psychology_cognitive_science",
            "modern_languages_linguistics",
        ],
        campus_activities=[
            ActivityId.OUTDOOR_TRAVEL,
            ActivityId.SPORTS_ATHLETICS,
            ActivityId.VOLUNTEERING_COMMUNITY,
            ActivityId.ROBOTICS_CODING,
            ActivityId.ENTREPRENEURSHIP,
        ],
        lifestyle_tags=[
            LifestyleTag.CAMPUS_TOWN,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        annual_cost_usd=_usd_cost(36200, 1400, 4900, 1600, 850),
        scholarship_note=(
            "IMES merit scholarships plus UBC Vantage One Academic English bridge program."
        ),
        part_time_work_note="24 hrs/wk off-campus plus Vancouver Co-Op internship terms.",
        official_url="https://www.ubc.ca",
        summary=(
            "Scenic Pacific peninsula university in Vancouver known for sustainability, "
            "engineering, kinesiology, and international business."
        ),
        schedule=_sched(
            admissions_process="EducationPlannerBC application plus Personal Profile essays.",
            credit_and_study_system="120 credits over 4 years with optional Co-Op extensions.",
            attendance_and_grading="Percentage grading (0-100%) with lab assessments.",
            academic_prerequisites="Senior secondary math and science aligned with faculty.",
            standardized_exams="No SAT required.",
            language_requirement="IELTS 6.5 (6.0 min) or TOEFL 90+ (or Vantage One bridge).",
            portfolio_or_interview="Personal Profile essays required; Sauder video interview.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: 11-year graduates enter directly with top national "
                "scores or via the 11-month UBC Vantage College credit-bearing bridge."
            ),
            academic_calendar="September-April (Winter Session Terms 1 & 2).",
            typical_class_hours="16-20 class/lab hours/week.",
            daily_blocks=[
                ("09:00-12:00", "Engineering, Science, or Kinesiology Lectures"),
                ("13:00-16:00", "Lab Experiments & Sauder Business Cases"),
                ("16:30-18:30", "Pacific Spirit Trail Run, Varsity & Clubs"),
                ("19:00-21:30", "Irving K. Barber Learning Centre Study"),
            ],
            milestones=[
                ("Dec 01", "First-round award & scholarship deadline"),
                ("Jan 15", "General international application deadline"),
                ("Mar-Apr", "Admission offers & first-year residence lottery"),
                ("Sep 02", "Imagine UBC campus welcome day"),
            ],
            visa_lead_time="10-14 weeks for Study Permit.",
        ),
    ),
    Institution(
        id="inst-jp-waseda",
        name="Waseda University (English-Track Undergraduate)",
        country_code="JP",
        city="Tokyo",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="Japanese Private Research University (English Degree)",
        credential="BSc / BEng / BA",
        duration_years=4.0,
        instruction_languages=["English", "Japanese"],
        offered_major_ids=[
            "software_engineering_ai",
            "robotics_mechatronics",
            "economics_fintech",
            "international_business_mgmt",
            "law_international_relations",
            "media_film_graphic_arts",
            "modern_languages_linguistics",
        ],
        campus_activities=[
            ActivityId.DEBATE_MUN,
            ActivityId.ROBOTICS_CODING,
            ActivityId.MUSIC_THEATER,
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.STUDENT_LEADERSHIP,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(11800, 1200, 4000, 1500, 750),
        scholarship_note=(
            "Waseda 50%-100% tuition waivers and JASSO monthly stipends for international "
            "students."
        ),
        part_time_work_note="Up to 28 hrs/wk with permit; Tokyo tech internships & tutoring.",
        official_url="https://www.waseda.jp/top/en/",
        summary=(
            "Flagship central Tokyo university offering full 4-year English-taught degrees in "
            "CS, robotics, economics, political science, and global studies."
        ),
        schedule=_sched(
            admissions_process="Online document screening plus live international interview.",
            credit_and_study_system="124 credits over 4 years combining major seminars & Japanese.",
            attendance_and_grading="A+-F GPA grading with seminar participation and exams.",
            academic_prerequisites="12 years of schooling (or MEXT-designated 11-year diploma).",
            standardized_exams="SAT, ACT, IB, or EJU accepted.",
            language_requirement="TOEFL iBT 90+ or IELTS 6.5+ (no prior Japanese required).",
            portfolio_or_interview="Online interview for FSE/SILS/PSE applicants.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: 11-year applicants require MEXT-designated school "
                "status or a 1-year Japanese university preparatory foundation."
            ),
            academic_calendar="April and September intakes (two 15-week semesters/yr).",
            typical_class_hours="16-20 class hours/week.",
            daily_blocks=[
                ("09:00-12:15", "English-Track CS, Econ, or Policy Lectures"),
                ("13:10-16:25", "Zemi Research Seminar & Japanese Language"),
                ("16:45-18:45", "Waseda Circle Clubs (MUN, Music, Robotics)"),
                ("19:30-21:30", "WISH Dorm Study & Cultural Exchange"),
            ],
            milestones=[
                ("Jan-Feb", "September-entry application window"),
                ("Apr", "Online interviews & screening results"),
                ("Jun", "CoE & Tokyo WISH dormitory placement"),
                ("Sep 21", "Fall entrance ceremony in Shinjuku/Waseda"),
            ],
            visa_lead_time="10-14 weeks for Certificate of Eligibility and Japanese Student Visa.",
        ),
    ),
    Institution(
        id="inst-nl-tu-delft",
        name="Delft University of Technology (TU Delft)",
        country_code="NL",
        city="Delft",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="Dutch Public Technical University",
        credential="Bachelor of Science (BSc)",
        duration_years=3.0,
        instruction_languages=["English", "Dutch"],
        offered_major_ids=[
            "software_engineering_ai",
            "robotics_mechatronics",
            "mechanical_aerospace_eng",
            "architecture_civil_eng",
            "ux_digital_product_design",
            "environmental_earth_science",
        ],
        campus_activities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.MAKER_CULINARY,
            ActivityId.OUTDOOR_TRAVEL,
            ActivityId.SPORTS_ATHLETICS,
        ],
        lifestyle_tags=[
            LifestyleTag.CAMPUS_TOWN,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(18600, 950, 4100, 1450, 750),
        scholarship_note=(
            "EU tuition ~EUR 2,530/yr; non-EU ~EUR 17,000/yr with Dream Team and excellence "
            "grants."
        ),
        part_time_work_note="EU unlimited; non-EU 16 hrs/wk TWV; famous Dream Hall teams.",
        official_url="https://www.tudelft.nl/en/",
        summary=(
            "Continental Europe's top engineering and design university offering intensive "
            "3-year English-taught BSc degrees in CS, Aerospace, and Architecture."
        ),
        schedule=_sched(
            admissions_process="Studielink registration plus Numerus Fixus selection exam.",
            credit_and_study_system="180 ECTS over 3 years across 4 quarters/year.",
            attendance_and_grading=(
                "Dutch 1-10 grading with Binding Study Advice (45/60 ECTS Yr 1)."
            ),
            academic_prerequisites="VWO / 12-year diploma with advanced Mathematics and Physics.",
            standardized_exams="Mandatory online Numerus Fixus selection test (Feb-Mar).",
            language_requirement="IELTS 6.5-7.0 or TOEFL 90-100.",
            portfolio_or_interview="Design assignment required for Industrial Design/Arch.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: 11-year graduates must complete 1 year of university "
                "STEM study or a recognized Dutch Foundation Year before BSc entry."
            ),
            academic_calendar="September to July across four 10-week quarters.",
            typical_class_hours="24-28 hours/week of lectures, CAD, and Dream Hall labs.",
            daily_blocks=[
                ("08:45-12:30", "Calculus, Aerospace, or CS Lectures"),
                ("13:45-17:30", "Project Lab, CAD Studio & Lab Practicum"),
                ("18:00-20:00", "Solar Car / Robotics Dream Team & Cycling"),
                ("20:30-22:00", "TU Delft Library Revision"),
            ],
            milestones=[
                ("Jan 15", "Strict Studielink Numerus Fixus deadline"),
                ("Feb-Mar", "Selection exam & ranking assignments"),
                ("Apr 15", "Official ranking numbers & seat offers"),
                ("Sep 01", "Delft OWee introduction & classes start"),
            ],
            visa_lead_time="8-12 weeks for MVV and IND residence permit.",
        ),
    ),
    Institution(
        id="inst-nl-uva",
        name="University of Amsterdam (UvA)",
        country_code="NL",
        city="Amsterdam",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="Dutch Public Research University",
        credential="BSc / BA",
        duration_years=3.0,
        instruction_languages=["English", "Dutch"],
        offered_major_ids=[
            "data_science_analytics",
            "psychology_cognitive_science",
            "economics_fintech",
            "international_business_mgmt",
            "law_international_relations",
            "media_film_graphic_arts",
            "modern_languages_linguistics",
        ],
        campus_activities=[
            ActivityId.DEBATE_MUN,
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.ART_MEDIA,
            ActivityId.VOLUNTEERING_COMMUNITY,
            ActivityId.STUDENT_LEADERSHIP,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        annual_cost_usd=_usd_cost(13800, 1000, 4300, 1700, 750),
        scholarship_note=(
            "EU ~EUR 2,530/yr; non-EU ~EUR 10,500-14,500/yr plus Amsterdam Merit grants."
        ),
        part_time_work_note="Non-EU 16 hrs/wk TWV; thriving Amsterdam FinTech & media jobs.",
        official_url="https://www.uva.nl/en",
        summary=(
            "Cosmopolitan Amsterdam research university with English-taught BSc/BA degrees "
            "and an on-campus ONCAMPUS Foundation bridge for 11-year graduates."
        ),
        schedule=_sched(
            admissions_process="Studielink portal plus UvA matching or Fixus selection test.",
            credit_and_study_system="180 ECTS over 3 years; BSA requires 48/60 ECTS in Year 1.",
            attendance_and_grading="Mandatory tutorial seminars; Dutch 1-10 grading.",
            academic_prerequisites="VWO / 12-year diploma with strong Math for Econ/Psych.",
            standardized_exams="Selection test for Psychology and Business Administration.",
            language_requirement="IELTS 6.5-7.0 or TOEFL 92+.",
            portfolio_or_interview="Interview required for PPLE (Politics, Psych, Law, Econ).",
            age_and_guardian_rule=(
                "Post-11th bridge rule: 11-year graduates complete the 1-year ONCAMPUS "
                "Amsterdam Foundation on UvA campus before entering Year 1."
            ),
            academic_calendar="September to June across two semesters (8-8-4 block structure).",
            typical_class_hours="16-20 lecture and tutorial hours/week.",
            daily_blocks=[
                ("09:00-12:00", "Roeterseiland Economics, Psych, or Media Lectures"),
                ("13:00-16:00", "Quantitative Tutorials & Research Workshops"),
                ("16:30-18:30", "Student Associations, Debate & Canal Cycling"),
                ("19:00-21:30", "Library Reading & Statistical Modeling"),
            ],
            milestones=[
                ("Jan 15", "Fixus deadline (May 01 for non-Fixus tracks)"),
                ("Mar", "Online selection test & matching"),
                ("May", "Housing lottery & visa dossier prep"),
                ("Aug 28", "Intreeweek Amsterdam onboarding"),
            ],
            visa_lead_time="8-12 weeks for MVV and IND permit.",
        ),
    ),
    Institution(
        id="inst-au-melbourne",
        name="University of Melbourne",
        country_code="AU",
        city="Melbourne",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="Australian Group of Eight University (+ Trinity Foundation)",
        credential="Bachelor of Science / Commerce / Design",
        duration_years=3.5,
        instruction_languages=["English"],
        offered_major_ids=[
            "biomedical_engineering",
            "biotechnology_life_sciences",
            "medicine_premed_health",
            "data_science_analytics",
            "economics_fintech",
            "architecture_civil_eng",
            "sports_science_kinesiology",
            "environmental_earth_science",
        ],
        campus_activities=[
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.SPORTS_ATHLETICS,
            ActivityId.OUTDOOR_TRAVEL,
            ActivityId.VOLUNTEERING_COMMUNITY,
            ActivityId.DEBATE_MUN,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        annual_cost_usd=_usd_cost(34500, 1600, 4700, 1750, 850),
        scholarship_note=(
            "Melbourne International Undergraduate Scholarships (25%-100% fee remission)."
        ),
        part_time_work_note="48 hrs/fortnight in semester and unlimited during breaks.",
        official_url="https://www.unimelb.edu.au",
        summary=(
            "Australia's #1 research university featuring the flexible Melbourne Model and "
            "Trinity College Foundation bridge for 11-year graduates."
        ),
        schedule=_sched(
            admissions_process="Direct online portal or Trinity College Foundation entry.",
            credit_and_study_system="300 credit points (3-year Bachelor + breadth electives).",
            attendance_and_grading="H1-H3 Honours percentage grading with lab work.",
            academic_prerequisites="12-yr ATAR/IB equivalent or Trinity Foundation for 11-yr.",
            standardized_exams="SAT accepted for US curricula; otherwise school transcripts.",
            language_requirement="IELTS 6.5 (no band < 6.0) or TOEFL 79+.",
            portfolio_or_interview="Optional Design portfolio; no general interview.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: 11-year graduates complete 1-year Trinity College "
                "Foundation Studies guaranteeing Melbourne Bachelor progression."
            ),
            academic_calendar="Semester 1 (Feb-Jun) and Semester 2 (Jul-Nov).",
            typical_class_hours="16-20 hours/week across lectures, labs, and tutorials.",
            daily_blocks=[
                ("09:00-12:00", "Parkville Campus Lectures & Bio/Data Labs"),
                ("13:00-16:00", "Tutorials, Breadth Electives & Design Studio"),
                ("16:15-18:15", "Melbourne Uni Sport, MUN & Volunteering"),
                ("19:00-21:30", "Residential College Study & Assignments"),
            ],
            milestones=[
                ("Nov 30", "Semester 1 (February) direct application deadline"),
                ("Dec", "Offer acceptance, OSHC & CoE issuance"),
                ("Jan", "Subclass 500 visa & residential college move-in"),
                ("Feb 24", "Melbourne O-Week & classes commence"),
            ],
            visa_lead_time="8-12 weeks for CoE and Subclass 500 visa.",
        ),
    ),
    Institution(
        id="inst-sg-nus",
        name="National University of Singapore (NUS)",
        country_code="SG",
        city="Singapore",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="Singapore Autonomous Research University",
        credential="BComp / BEng / BSc / BBA (Hons)",
        duration_years=4.0,
        instruction_languages=["English"],
        offered_major_ids=[
            "software_engineering_ai",
            "data_science_analytics",
            "cybersecurity_networks",
            "biomedical_engineering",
            "medicine_premed_health",
            "economics_fintech",
            "ux_digital_product_design",
            "entrepreneurship_product_mgmt",
        ],
        campus_activities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.STUDENT_LEADERSHIP,
            ActivityId.GAMING_ESPORTS,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(24500, 950, 3800, 1500, 750),
        scholarship_note=(
            "MOE Tuition Grant (~45% subsidy) plus ASEAN & Science/Tech full scholarships."
        ),
        part_time_work_note="16 hrs/wk term-time plus NUS Overseas Colleges startup internships.",
        official_url="https://www.nus.edu.sg",
        summary=(
            "Asia's top-ranked English-medium research university leading in AI, computing, "
            "biomedical engineering, and global startup immersion."
        ),
        schedule=_sched(
            admissions_process="Competitive academic, Olympiad, and achievement-based review.",
            credit_and_study_system="160 modular units over 4-year Honours with UROP research.",
            attendance_and_grading="5.0 CAP (Cumulative Average Point) scale.",
            academic_prerequisites="12 years of schooling (IB, A-Levels, APs, or national 12-yr).",
            standardized_exams="SAT/ACT required for select international curricula.",
            language_requirement="IELTS 6.5 or TOEFL 92+.",
            portfolio_or_interview="Interview/portfolio required for Design, Arch, and Med.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: 11-year graduates require 1 year of university study, "
                "12th-grade bridge, or Polytechnic credential prior to Year 1 entry."
            ),
            academic_calendar="August-December and January-May.",
            typical_class_hours="18-22 lecture/lab/recitation hours/week.",
            daily_blocks=[
                ("09:00-12:00", "COM / Engineering Lectures & Labs"),
                ("12:00-13:00", "UTown Dining & Innovation Commons"),
                ("13:30-16:30", "Computing Recitations & Startup Workshops"),
                ("17:00-19:00", "Hackerspace, Esports, or Residential College Sport"),
                ("19:30-22:00", "UTown 24h Study Pods & Coding Sprints"),
            ],
            milestones=[
                ("Nov-Feb 26", "International undergraduate application window"),
                ("Mar-Apr", "Scholarship interviews & Design/Med assessments"),
                ("May-Jun", "Offer acceptance, Tuition Grant & Student's Pass"),
                ("Aug 04", "UTown move-in & freshman orientation"),
            ],
            visa_lead_time="6-10 weeks for ICA SOLAR Student's Pass.",
        ),
    ),
    Institution(
        id="inst-kr-kaist",
        name="KAIST (Korea Advanced Institute of Science & Technology)",
        country_code="KR",
        city="Daejeon",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="South Korean National STEM Research University",
        credential="BSc / BEng",
        duration_years=4.0,
        instruction_languages=["English", "Korean"],
        offered_major_ids=[
            "software_engineering_ai",
            "robotics_mechatronics",
            "data_science_analytics",
            "cybersecurity_networks",
            "mechanical_aerospace_eng",
            "biomedical_engineering",
            "biotechnology_life_sciences",
        ],
        campus_activities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.GAMING_ESPORTS,
            ActivityId.SPORTS_ATHLETICS,
        ],
        lifestyle_tags=[
            LifestyleTag.CAMPUS_TOWN,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(6200, 800, 3400, 1200, 650),
        scholarship_note=(
            "KAIST Scholarship waives 100% tuition plus KRW 350,000/mo stipend for nearly "
            "all admitted international undergraduates."
        ),
        part_time_work_note="Paid URP undergraduate research grants plus 20 hrs/wk D-2 allowance.",
        official_url="https://www.kaist.ac.kr/en/",
        summary=(
            "Korea's flagship English-taught STEM institute offering full-tuition scholarships "
            "and an undeclared freshman year across robotics, AI, and bioengineering."
        ),
        schedule=_sched(
            admissions_process="Holistic academic, Olympiad, and STEM interview evaluation.",
            credit_and_study_system="Undeclared Freshman Year; 138 credits across 4 years.",
            attendance_and_grading="4.3 GPA scale with English-medium lectures and labs.",
            academic_prerequisites="Secondary graduation with rigorous Calculus, Physics & Chem.",
            standardized_exams="SAT, AP, or IB optional but strengthening.",
            language_requirement="IELTS 6.5 or TOEFL iBT 83+.",
            portfolio_or_interview="Online technical STEM interview for shortlisted candidates.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: accepts top 11-year national secondary graduates "
                "directly alongside 12-year diplomas; under-18s stay in supervised dorms."
            ),
            academic_calendar="Spring (Mar-Jun) and Fall (Sep-Dec) intakes.",
            typical_class_hours="18-22 lecture and lab hours/week.",
            daily_blocks=[
                ("09:00-12:00", "English-Taught Calculus, Physics & CS Lectures"),
                ("13:30-16:30", "URP Research Lab & Robotics Prototyping"),
                ("17:00-18:30", "Clubs, Startup Garage & Campus Sports"),
                ("18:30-19:30", "Daejeon Campus Cafeteria Dinner"),
                ("20:00-22:30", "Dormitory Study & Peer Problem Sessions"),
            ],
            milestones=[
                ("Oct / Jan", "Early & Regular Fall application deadlines"),
                ("Feb / Apr", "Online technical interviews"),
                ("Mar / May", "KAIST Scholarship decision & D-2 visa prep"),
                ("Aug 25", "Fall orientation & dormitory check-in"),
            ],
            visa_lead_time="8-12 weeks for Certificate of Admission and Korean D-2 visa.",
        ),
    ),
    Institution(
        id="inst-fr-sciences-po",
        name="Sciences Po Paris (Undergraduate College)",
        country_code="FR",
        city="Paris",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="French Grand Etablissement (Social Sciences, Law & Econ)",
        credential="Bachelor of Arts (BA)",
        duration_years=3.0,
        instruction_languages=["English", "French"],
        offered_major_ids=[
            "law_international_relations",
            "economics_fintech",
            "international_business_mgmt",
            "psychology_cognitive_science",
            "environmental_earth_science",
            "modern_languages_linguistics",
        ],
        campus_activities=[
            ActivityId.DEBATE_MUN,
            ActivityId.VOLUNTEERING_COMMUNITY,
            ActivityId.STUDENT_LEADERSHIP,
            ActivityId.MUSIC_THEATER,
            ActivityId.OUTDOOR_TRAVEL,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        annual_cost_usd=_usd_cost(15600, 1100, 4300, 1700, 700),
        scholarship_note=(
            "Emile Boutmy Excellence Scholarships (EUR 3,900-14,720/yr) for non-EU students."
        ),
        part_time_work_note="Up to 964 hrs/yr plus mandatory Civic Learning field internship.",
        official_url="https://www.sciencespo.fr/en/",
        summary=(
            "World #2 Politics & International Studies university offering English-taught "
            "3-year BA degrees with a mandatory 3rd year abroad."
        ),
        schedule=_sched(
            admissions_process="International online dossier, essays, and 25-min oral interview.",
            credit_and_study_system="180 ECTS (2 years in France + 3rd year exchange abroad).",
            attendance_and_grading="Strict seminar attendance; French 0-20 grading scale.",
            academic_prerequisites="French Bac, 12-yr diploma, or top 11-yr honors certificate.",
            standardized_exams="No SAT required.",
            language_requirement="IELTS 7.0 / TOEFL 100 for English tracks.",
            portfolio_or_interview="Mandatory 25-minute live analytical oral interview.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: top 11-year national graduates are eligible for direct "
                "entry upon passing dossier review and live analytical interview."
            ),
            academic_calendar="Late August/September to May.",
            typical_class_hours="18-22 lecture and seminar hours/week.",
            daily_blocks=[
                ("08:30-12:30", "Law, Economics & Political Theory Seminars"),
                ("13:30-16:30", "Methodological Tutorials & Foreign Languages"),
                ("17:00-19:00", "Debate Union, MUN & Civic NGO Projects"),
                ("19:30-21:30", "Saint-Germain Library Reading & Briefs"),
            ],
            milestones=[
                ("Nov-Feb", "International rolling application & Boutmy grant window"),
                ("Mar-Apr", "Live analytical interview invitations"),
                ("May", "Admission decision & Campus France VLS-TS filing"),
                ("Aug 25", "Welcome Programme in Paris / regional campuses"),
            ],
            visa_lead_time="8-12 weeks for Campus France and VLS-TS visa.",
        ),
    ),
    Institution(
        id="inst-ch-eth-zurich",
        name="ETH Zurich",
        country_code="CH",
        city="Zurich",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="Swiss Federal Technical University",
        credential="Bachelor of Science (BSc)",
        duration_years=3.0,
        instruction_languages=["German", "English"],
        offered_major_ids=[
            "software_engineering_ai",
            "robotics_mechatronics",
            "data_science_analytics",
            "mechanical_aerospace_eng",
            "architecture_civil_eng",
            "biomedical_engineering",
            "environmental_earth_science",
        ],
        campus_activities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.OUTDOOR_TRAVEL,
            ActivityId.SPORTS_ATHLETICS,
            ActivityId.ENTREPRENEURSHIP,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(2400, 1400, 5800, 2000, 900),
        scholarship_note=(
            "Ultra-low Swiss public tuition (~CHF 730/semester base) combined with top-10 "
            "global STEM reputation."
        ),
        part_time_work_note="15 hrs/wk after 6 months; high-paying Swiss lab assistantships.",
        official_url="https://ethz.ch/en.html",
        summary=(
            "Continental Europe's highest-ranked STEM university in Zurich combining "
            "world-class CS, robotics, and architecture with ultra-low public tuition."
        ),
        schedule=_sched(
            admissions_process="Matura equivalency check or ETH Reduced/Comprehensive Exam.",
            credit_and_study_system="180 ECTS over 3 years anchored by Year-1 Basisprüfung.",
            attendance_and_grading="Swiss 1.0-6.0 grading (4.0 pass); intensive exam blocks.",
            academic_prerequisites="Swiss Matura or 12-yr STEM diploma (Math/Physics/Chem).",
            standardized_exams="ETH Entrance Exam required if certificate lacks direct access.",
            language_requirement="German C1 (Goethe C1/TestDaF) mandatory for Year 1 BSc.",
            portfolio_or_interview="Architecture entrance design test/portfolio required.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: 11-year graduates must pass the ETH Entrance Exam "
                "(commonly via a 1-year Swiss prep course) plus German C1 certification."
            ),
            academic_calendar="Autumn (Sep-Dec) and Spring (Feb-May).",
            typical_class_hours="24-28 lecture and exercise hours/week.",
            daily_blocks=[
                ("08:15-12:00", "Linear Algebra, Analysis & CS/Physics Lectures"),
                ("13:15-16:45", "Exercise Groups & Robotics/Bio Labs"),
                ("17:15-19:00", "ASVZ Alpine Sports & Student Rocket/AI Teams"),
                ("19:30-22:00", "Independent Problem Sets"),
            ],
            milestones=[
                ("Nov 01", "Application opens for next Autumn semester"),
                ("Mar 31 / Apr 30", "Standard international & entrance exam deadlines"),
                ("Jun", "German C1 proof submission & Cantonal B Permit"),
                ("Sep 15", "Zurich Erstsemestrigen-Tag & classes start"),
            ],
            visa_lead_time="12-16 weeks for Swiss Cantonal B Permit and National D Visa.",
        ),
    ),
    Institution(
        id="inst-ie-tcd",
        name="Trinity College Dublin (TCD)",
        country_code="IE",
        city="Dublin",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="Irish Research University (+ International Foundation)",
        credential="BA / BSc / BAI (Hons)",
        duration_years=4.0,
        instruction_languages=["English"],
        offered_major_ids=[
            "software_engineering_ai",
            "biomedical_engineering",
            "medicine_premed_health",
            "psychology_cognitive_science",
            "economics_fintech",
            "law_international_relations",
            "sports_science_kinesiology",
            "modern_languages_linguistics",
        ],
        campus_activities=[
            ActivityId.DEBATE_MUN,
            ActivityId.ROBOTICS_CODING,
            ActivityId.SPORTS_ATHLETICS,
            ActivityId.MUSIC_THEATER,
            ActivityId.VOLUNTEERING_COMMUNITY,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.MILD_CLIMATE,
            LifestyleTag.ENGLISH_FRIENDLY,
            LifestyleTag.TECH_HUB,
            LifestyleTag.PART_TIME_WORK_FRIENDLY,
        ],
        annual_cost_usd=_usd_cost(28900, 1300, 4500, 1700, 800),
        scholarship_note=(
            "Global Excellence Undergraduate Scholarships (EUR 5,000/yr) and Foundation "
            "bursaries."
        ),
        part_time_work_note="Stamp 2 allows 20 hrs/wk during term and 40 hrs/wk on holidays.",
        official_url="https://www.tcd.ie",
        summary=(
            "Ireland's historic top-ranked university in central Dublin offering English-taught "
            "Honours degrees and an International Foundation bridge for 11-year students."
        ),
        schedule=_sched(
            admissions_process="TCD non-EU portal (or CAO for EU) evaluating transcripts.",
            credit_and_study_system=(
                "240 ECTS over 4 years culminating in a Senior Sophister thesis."
            ),
            attendance_and_grading="Irish First / II.1 / II.2 Honours classification.",
            academic_prerequisites="12-yr IB/A-Levels/APs or Trinity International Foundation.",
            standardized_exams="HPAT required for Medicine; SAT optional for US tracks.",
            language_requirement="IELTS 6.5 (no band < 6.0) or TOEFL 90+.",
            portfolio_or_interview="Music/Drama audition only; standard degrees have no interview.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: 11-year graduates complete the 1-year Trinity "
                "International Foundation Programme before entering Year 1."
            ),
            academic_calendar="Michaelmas (Sep-Dec) and Hilary (Jan-May) terms.",
            typical_class_hours="16-20 lecture, lab, and tutorial hours/week.",
            daily_blocks=[
                ("09:00-12:00", "Historic Campus Lectures & Engineering Labs"),
                ("13:00-16:00", "Tutorials, Biomedical Practicums & Essay Seminars"),
                ("16:30-18:30", "The Hist/Phil Debate, Rugby & Music Societies"),
                ("19:00-21:30", "Berkeley Library Study & Halls Dinner"),
            ],
            milestones=[
                ("Nov 01", "Applications open for next September"),
                ("Feb 01", "Priority scholarship & Medicine deadline"),
                ("Apr-May", "Offers, Trinity Hall booking & Irish D-Study Visa"),
                ("Sep 08", "Freshers' Week in Dublin"),
            ],
            visa_lead_time="8-12 weeks for Irish D-Study Visa.",
        ),
    ),
    Institution(
        id="inst-cz-ctu-prague",
        name="Czech Technical University in Prague (CTU / CVUT)",
        country_code="CZ",
        city="Prague",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="Czech Public Technical University",
        credential="Bachelor of Science / Eng (Bc.)",
        duration_years=3.5,
        instruction_languages=["English", "Czech"],
        offered_major_ids=[
            "software_engineering_ai",
            "robotics_mechatronics",
            "cybersecurity_networks",
            "mechanical_aerospace_eng",
            "architecture_civil_eng",
            "biomedical_engineering",
        ],
        campus_activities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.GAMING_ESPORTS,
            ActivityId.OUTDOOR_TRAVEL,
            ActivityId.SPORTS_ATHLETICS,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(5400, 650, 2900, 1150, 550),
        scholarship_note=(
            "English BSc tuition ~EUR 4,800-5,400/yr; Czech-taught degrees are 100% "
            "tuition-free."
        ),
        part_time_work_note="Free Czech labor-market access for accredited degree students.",
        official_url="https://www.cvut.cz/en",
        summary=(
            "Central Europe's oldest technical university in Prague offering affordable "
            "English-taught BSc degrees in AI, robotics, cybersecurity, and architecture."
        ),
        schedule=_sched(
            admissions_process="Faculty online application plus math entrance test.",
            credit_and_study_system="180 ECTS over 3 years plus bachelor thesis defense.",
            attendance_and_grading="ECTS A-F grading with mandatory laboratory sign-offs.",
            academic_prerequisites="Secondary diploma + Nostrifikace equivalency & Math.",
            standardized_exams="CTU online/in-person Mathematics test.",
            language_requirement="IELTS 6.0 / B2 English (or B2 Czech for free tracks).",
            portfolio_or_interview="Architecture drawing test and portfolio required.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: 11-year graduates pass Czech Nostrifikace equivalency "
                "exams or complete a 1-year CTU/UJOP foundation before Bachelor enrollment."
            ),
            academic_calendar="Winter (Oct-Feb) and Summer (Feb-Jun).",
            typical_class_hours="22-26 lecture and lab hours/week.",
            daily_blocks=[
                ("08:30-12:00", "Dejvice Campus Math, CS & Engineering Lectures"),
                ("13:00-16:00", "Robotics, Cyber & CAD Practicums"),
                ("16:30-18:30", "Formula Student, Esports & Hiking Clubs"),
                ("19:00-21:30", "Strahov Dorm Study & Team Coding"),
            ],
            milestones=[
                ("Mar 31", "English Bachelor application deadline (round 1)"),
                ("May", "Math entrance exam & Nostrifikace filing"),
                ("Jun-Jul", "Admission decision & Czech Long-Term Visa"),
                ("Sep 25", "Orientation & dorm registration in Prague"),
            ],
            visa_lead_time="10-14 weeks for Czech Long-Term Student Visa.",
        ),
    ),
    Institution(
        id="inst-pl-warsaw-tech",
        name="Warsaw University of Technology (WUT)",
        country_code="PL",
        city="Warsaw",
        grade_track=GradeTrack.POST_11TH,
        pathway_type="Polish Public Technical University",
        credential="BSc in Engineering (Inz. / BSc)",
        duration_years=3.5,
        instruction_languages=["English", "Polish"],
        offered_major_ids=[
            "software_engineering_ai",
            "robotics_mechatronics",
            "data_science_analytics",
            "mechanical_aerospace_eng",
            "architecture_civil_eng",
            "economics_fintech",
        ],
        campus_activities=[
            ActivityId.ROBOTICS_CODING,
            ActivityId.RESEARCH_OLYMPIADS,
            ActivityId.ENTREPRENEURSHIP,
            ActivityId.SPORTS_ATHLETICS,
            ActivityId.GAMING_ESPORTS,
        ],
        lifestyle_tags=[
            LifestyleTag.LARGE_METRO,
            LifestyleTag.FOUR_SEASONS,
            LifestyleTag.LOW_TUITION,
            LifestyleTag.TECH_HUB,
        ],
        annual_cost_usd=_usd_cost(4200, 600, 2800, 1100, 500),
        scholarship_note=(
            "English BEng tuition ~EUR 3,000-4,000/yr; NAWA Stefan Banach grants available."
        ),
        part_time_work_note="Full-time degree students need no Polish work permit.",
        official_url="https://www.pw.edu.pl/engpw",
        summary=(
            "Poland's #1 engineering university in Warsaw delivering affordable English-taught "
            "BSc engineering degrees and a 1-year International Foundation Year."
        ),
        schedule=_sched(
            admissions_process="IRK portal ranking by secondary Mathematics and Physics.",
            credit_and_study_system="210 ECTS over 3.5 years (7 semesters) plus thesis.",
            attendance_and_grading="Polish 2.0-5.0 grading with project labs and exams.",
            academic_prerequisites="Secondary diploma with Math & Physics (or WUT Foundation).",
            standardized_exams="No SAT required; Architecture requires drawing aptitude test.",
            language_requirement="IELTS 6.0 / B2 English.",
            portfolio_or_interview="Architecture drawing exam only.",
            age_and_guardian_rule=(
                "Post-11th bridge rule: 11-year diplomas accepted via Polish recognition or "
                "the 1-year WUT International Foundation Year."
            ),
            academic_calendar="Winter (Oct-Feb) and Summer (Feb-Jun).",
            typical_class_hours="22-26 lecture and lab hours/week.",
            daily_blocks=[
                ("08:15-12:00", "Mathematics, Mechanics & CS Core Lectures"),
                ("13:00-16:00", "Aerospace, Robotics & Programming Labs"),
                ("16:30-18:30", "PW Rocketry / Robotics Clubs & Sports"),
                ("19:00-21:30", "Dormitory Study & Exam Prep"),
            ],
            milestones=[
                ("May-Jul", "IRK international portal application window"),
                ("Jul 20", "Ranking results & tuition deposit"),
                ("Aug", "Polish Type D visa & Warsaw dorm placement"),
                ("Oct 01", "Inauguration & fall lectures begin"),
            ],
            visa_lead_time="8-12 weeks for Polish Type D Visa.",
        ),
    ),
)


def _ratings(
    overrides: dict[SubjectId, tuple[int, int]],
    default_k: int = 3,
    default_e: int = 3,
) -> list[SubjectRating]:
    return [
        SubjectRating(
            subject_id=subject_id,
            knowledge=overrides.get(subject_id, (default_k, default_e))[0],
            enjoyment=overrides.get(subject_id, (default_k, default_e))[1],
        )
        for subject_id in SubjectId
    ]


PRESETS: tuple[QuizPreset, ...] = (
    QuizPreset(
        id="preset-9th",
        label="9th Grade: Tech & Robotics Explorer",
        description=(
            "Strong math/CS curiosity looking for hands-on post-9th colleges in tech hubs."
        ),
        submission=QuizSubmission(
            grade_track=GradeTrack.POST_9TH,
            subject_ratings=_ratings(
                {
                    SubjectId.MATHEMATICS: (5, 5),
                    SubjectId.PHYSICS: (4, 5),
                    SubjectId.COMPUTER_SCIENCE: (5, 5),
                    SubjectId.CHEMISTRY: (3, 3),
                    SubjectId.BIOLOGY: (2, 2),
                    SubjectId.LITERATURE_WRITING: (3, 3),
                    SubjectId.HISTORY_SOCIAL: (2, 2),
                    SubjectId.ECONOMICS_BUSINESS: (3, 4),
                    SubjectId.ART_DESIGN: (3, 4),
                    SubjectId.FOREIGN_LANGUAGES: (3, 4),
                    SubjectId.GEOGRAPHY_EARTH: (3, 3),
                    SubjectId.PE_SPORTS: (3, 3),
                }
            ),
            preferred_activities=[
                ActivityId.ROBOTICS_CODING,
                ActivityId.RESEARCH_OLYMPIADS,
                ActivityId.GAMING_ESPORTS,
            ],
            budget_amount=18000.0,
            budget_period=BudgetPeriod.ANNUAL,
            currency=CurrencyCode.USD,
            preferred_countries=["JP", "DE", "CA", "SG", "CZ"],
            preferred_languages=["English"],
            lifestyle_tags=[LifestyleTag.TECH_HUB, LifestyleTag.LOW_TUITION],
            strict_country_filter=False,
            max_budget_filter_only=False,
        ),
    ),
    QuizPreset(
        id="preset-11th",
        label="11th Grade: Bio & Global Health",
        description=(
            "Life-sciences and public-health track targeting English-taught global "
            "universities."
        ),
        submission=QuizSubmission(
            grade_track=GradeTrack.POST_11TH,
            subject_ratings=_ratings(
                {
                    SubjectId.BIOLOGY: (5, 5),
                    SubjectId.CHEMISTRY: (4, 5),
                    SubjectId.MATHEMATICS: (4, 4),
                    SubjectId.PHYSICS: (3, 3),
                    SubjectId.COMPUTER_SCIENCE: (3, 3),
                    SubjectId.LITERATURE_WRITING: (4, 4),
                    SubjectId.HISTORY_SOCIAL: (4, 4),
                    SubjectId.ECONOMICS_BUSINESS: (3, 3),
                    SubjectId.ART_DESIGN: (2, 3),
                    SubjectId.FOREIGN_LANGUAGES: (4, 5),
                    SubjectId.GEOGRAPHY_EARTH: (3, 4),
                    SubjectId.PE_SPORTS: (3, 3),
                }
            ),
            preferred_activities=[
                ActivityId.VOLUNTEERING_COMMUNITY,
                ActivityId.RESEARCH_OLYMPIADS,
                ActivityId.DEBATE_MUN,
            ],
            budget_amount=38000.0,
            budget_period=BudgetPeriod.ANNUAL,
            currency=CurrencyCode.USD,
            preferred_countries=["GB", "CA", "NL", "AU", "IE"],
            preferred_languages=["English"],
            lifestyle_tags=[LifestyleTag.LARGE_METRO, LifestyleTag.ENGLISH_FRIENDLY],
            strict_country_filter=False,
            max_budget_filter_only=False,
        ),
    ),
    QuizPreset(
        id="preset-9th-arts-budget",
        label="9th Grade: Design & Culinary (Budget)",
        description=(
            "Creative student seeking affordable post-9th European design or culinary "
            "pathways."
        ),
        submission=QuizSubmission(
            grade_track=GradeTrack.POST_9TH,
            subject_ratings=_ratings(
                {
                    SubjectId.ART_DESIGN: (4, 5),
                    SubjectId.FOREIGN_LANGUAGES: (4, 5),
                    SubjectId.LITERATURE_WRITING: (4, 4),
                    SubjectId.ECONOMICS_BUSINESS: (3, 4),
                    SubjectId.MATHEMATICS: (2, 2),
                    SubjectId.PHYSICS: (2, 1),
                    SubjectId.CHEMISTRY: (3, 3),
                    SubjectId.BIOLOGY: (3, 3),
                    SubjectId.COMPUTER_SCIENCE: (3, 3),
                    SubjectId.HISTORY_SOCIAL: (3, 4),
                    SubjectId.GEOGRAPHY_EARTH: (3, 3),
                    SubjectId.PE_SPORTS: (3, 3),
                }
            ),
            preferred_activities=[
                ActivityId.ART_MEDIA,
                ActivityId.MAKER_CULINARY,
                ActivityId.MUSIC_THEATER,
            ],
            budget_amount=1100.0,
            budget_period=BudgetPeriod.MONTHLY,
            currency=CurrencyCode.EUR,
            preferred_countries=["DE", "FR", "IE", "NL"],
            preferred_languages=["English", "French", "German"],
            lifestyle_tags=[LifestyleTag.LOW_TUITION, LifestyleTag.MILD_CLIMATE],
            strict_country_filter=False,
            max_budget_filter_only=False,
        ),
    ),
)


COUNTRY_MAP: Mapping[str, CountryProfile] = MappingProxyType(
    {country.cca2: country for country in COUNTRIES}
)
SUBJECT_MAP: Mapping[SubjectId, SubjectInfo] = MappingProxyType(
    {subject.id: subject for subject in SUBJECTS}
)
ACTIVITY_MAP: Mapping[ActivityId, ActivityInfo] = MappingProxyType(
    {activity.id: activity for activity in ACTIVITIES}
)
MAJOR_MAP: Mapping[str, MajorProgram] = MappingProxyType(
    {major.id: major for major in MAJORS}
)
INSTITUTION_MAP: Mapping[str, Institution] = MappingProxyType(
    {institution.id: institution for institution in INSTITUTIONS}
)
PRESET_MAP: Mapping[str, QuizPreset] = MappingProxyType(
    {preset.id: preset for preset in PRESETS}
)


def get_countries() -> tuple[CountryProfile, ...]:
    """Return immutable tuple of curated country profiles."""
    return COUNTRIES


def get_country(cca2: str) -> CountryProfile | None:
    """Return country profile by 2-letter ISO code (case-insensitive), or None."""
    return COUNTRY_MAP.get(cca2.strip().upper())


def get_subjects() -> tuple[SubjectInfo, ...]:
    """Return immutable tuple of the 12 curated school subjects."""
    return SUBJECTS


def get_subject(subject_id: SubjectId) -> SubjectInfo | None:
    """Return subject metadata by SubjectId, or None."""
    return SUBJECT_MAP.get(subject_id)


def get_activities() -> tuple[ActivityInfo, ...]:
    """Return immutable tuple of the 12 curated extracurricular activities."""
    return ACTIVITIES


def get_activity(activity_id: ActivityId) -> ActivityInfo | None:
    """Return activity metadata by ActivityId, or None."""
    return ACTIVITY_MAP.get(activity_id)


def get_majors() -> tuple[MajorProgram, ...]:
    """Return immutable tuple of curated majors/professions."""
    return MAJORS


def get_major(major_id: str) -> MajorProgram | None:
    """Return major program by ID, or None."""
    return MAJOR_MAP.get(major_id)


def get_institutions(
    grade_track: GradeTrack | None = None,
    country_code: str | None = None,
) -> tuple[Institution, ...]:
    """Return curated institutions optionally filtered by grade_track and/or country_code."""
    normalized_country = country_code.strip().upper() if country_code else None
    items = INSTITUTIONS
    if grade_track is not None:
        items = tuple(inst for inst in items if inst.grade_track == grade_track)
    if normalized_country is not None:
        items = tuple(inst for inst in items if inst.country_code == normalized_country)
    return items


def get_institution(institution_id: str) -> Institution | None:
    """Return institution by ID, or None."""
    return INSTITUTION_MAP.get(institution_id)


def get_presets() -> tuple[QuizPreset, ...]:
    """Return immutable tuple of quick-start quiz presets."""
    return PRESETS


def get_preset(preset_id: str) -> QuizPreset | None:
    """Return quiz preset by ID, or None."""
    return PRESET_MAP.get(preset_id)
