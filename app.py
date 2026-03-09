import sqlite3
import secrets
import re
from functools import wraps
from pathlib import Path

from flask import Flask, flash, jsonify, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = "liberal-arts-demo-secret-key-change-in-production"

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "liberal_arts.db"

SEED_DATA = {
    "photos": [
        {
            "title": "NAVARASA 2026",
            "caption": "The annual production put up by the first years of liberal arts",
            "url": "/static/images/gallery/navarasa-2026.jpeg",
        },
        {
            "title": "LIBERATI",
            "caption": "Student association of the department",
            "url": "/static/images/gallery/liberati.jpeg",
        },
        {
            "title": "IKIC 2025",
            "caption": "NAvigating Towards a Sustainable Future: Artificial Intelligence and Society",
            "url": "/static/images/gallery/ikic-2025.jpeg",
        },
        {
            "title": "LIBERNIUM 2026",
            "caption": "Northeast India AT the Crossroad of Culture, Inclusion, and Sustainable Futures",
            "url": "/static/images/gallery/libernium-2026.jpeg",
        },
    ],
    "courses": [
        {"code": "LIB111-1A", "name": "Reading India", "credits": 4, "semester": 1, "category": "Foundation"},
        {"code": "LIB121-1B", "name": "Foundations of Political Thought", "credits": 4, "semester": 1, "category": "Foundation"},
        {"code": "LIB131-1C", "name": "Intermediate Mathematics", "credits": 3, "semester": 1, "category": "Foundation"},
        {"code": "LIB143-2B", "name": "Intermediate Python Programming", "credits": 4, "semester": 2, "category": "Foundation"},
        {"code": "LIB231-3A", "name": "Postcolonial Studies", "credits": 4, "semester": 3, "category": "Core"},
        {"code": "LIB243-4A", "name": "Social Entrepreneurship", "credits": 3, "semester": 4, "category": "Core"},
        {"code": "LIB351-5A", "name": "Public Policy Lab", "credits": 4, "semester": 5, "category": "Advanced"},
        {"code": "LIB362-5B", "name": "Leadership Praxis", "credits": 4, "semester": 5, "category": "Advanced"},
        {"code": "LIB471-6A", "name": "Applied Research Colloquium", "credits": 6, "semester": 6, "category": "Advanced"},
    ],
    "students": [
        {"name": "Aditi Nair", "roll_no": "LA2024-001", "year": "II", "mentor": "Dr. Meera Iyer"},
        {"name": "Rahul Sen", "roll_no": "LA2024-007", "year": "II", "mentor": "Dr. Kavita Rao"},
        {"name": "Fatima Khan", "roll_no": "LA2023-014", "year": "III", "mentor": "Prof. Daniel Mathew"},
        {"name": "Vikram Das", "roll_no": "LA2023-021", "year": "III", "mentor": "Dr. Meera Iyer"},
        {"name": "Neha Joseph", "roll_no": "LA2022-009", "year": "IV", "mentor": "Prof. Ananya Roy"},
    ],
    "placements": [
        {"year": 2025, "company": "ThinkEd Labs", "role": "Research Associate", "package": "8.2 LPA"},
        {"year": 2025, "company": "Civic Insight", "role": "Policy Analyst", "package": "9.5 LPA"},
        {"year": 2024, "company": "Storyline Media", "role": "Content Strategist", "package": "7.4 LPA"},
        {"year": 2024, "company": "EduBridge", "role": "Academic Program Coordinator", "package": "6.8 LPA"},
    ],
    "semester_offerings": {
        "Year 1": ["LIB111-1A", "LIB121-1B", "LIB131-1C", "LIB143-2B"],
        "Year 2": ["LIB231-3A", "LIB243-4A"],
        "Year 3": ["LIB351-5A", "LIB362-5B", "LIB471-6A"],
    },
    "faculty": [
        {"name": "Dr Prerena Srimaal", "designation": "Head of Department", "specialization": "Archaeology and Ancient History"},
        {"name": "Dr Priscilla Namrata Rozario", "designation": "Assistant Professor", "specialization": "History"},
        {"name": "Dr Namrata Borkotoky", "designation": "Assistant Professor", "specialization": "Environmental History"},
    ],
    "achievements": [
        "Ranked number 1 in NAAC",
        "Won National Humanities Innovation Grant for Digital Archive Project.",
        "Student-led journal selected for International Undergraduate Humanities Consortium.",
        "95% internship participation across graduating batch (2025).",
    ],
    "timetable": {
        "1": {
            "Monday": ["P8 (8:00-9:00) - LIB111-1A Reading India", "P9 (9:00-10:00) - LIB121-1B Foundations of Political Thought", "P10 (10:00-11:00) - LIB131-1C Intermediate Mathematics", "P11 (11:00-12:00) - Language Lab", "P12 (12:00-1:00) - Library Hour", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Mentoring"],
            "Tuesday": ["P8 (8:00-9:00) - LIB121-1B Foundations of Political Thought", "P9 (9:00-10:00) - LIB111-1A Reading India", "P10 (10:00-11:00) - LIB131-1C Intermediate Mathematics", "P11 (11:00-12:00) - Communication Skills", "P12 (12:00-1:00) - Immersive Project Studio", "P13 (1:00-2:00) - Writing Clinic", "P14 (2:00-3:00) - Peer Discussion"],
            "Wednesday": ["P8 (8:00-9:00) - LIB111-1A Reading India", "P9 (9:00-10:00) - LIB131-1C Intermediate Mathematics", "P10 (10:00-11:00) - LIB121-1B Foundations of Political Thought", "P11 (11:00-12:00) - Research Basics", "P12 (12:00-1:00) - Library Hour", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - NAVARASA Practice"],
            "Thursday": ["P8 (8:00-9:00) - LIB121-1B Foundations of Political Thought", "P9 (9:00-10:00) - LIB111-1A Reading India", "P10 (10:00-11:00) - LIB131-1C Intermediate Mathematics", "P11 (11:00-12:00) - Team Reflection", "P12 (12:00-1:00) - Immersive Project Studio", "P13 (1:00-2:00) - Faculty Hour", "P14 (2:00-3:00) - Skills Workshop"],
            "Friday": ["P8 (8:00-9:00) - LIB111-1A Reading India", "P9 (9:00-10:00) - LIB131-1C Intermediate Mathematics", "P10 (10:00-11:00) - LIB121-1B Foundations of Political Thought", "P11 (11:00-12:00) - Critical Reading Lab", "P12 (12:00-1:00) - Project Debrief", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Weekly Review"],
        },
        "2": {
            "Monday": ["P8 (8:00-9:00) - LIB143-2B Intermediate Python Programming", "P9 (9:00-10:00) - Data Structures Fundamentals", "P10 (10:00-11:00) - Quantitative Skills", "P11 (11:00-12:00) - Python Lab", "P12 (12:00-1:00) - Problem Solving Clinic", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Mentoring"],
            "Tuesday": ["P8 (8:00-9:00) - LIB143-2B Intermediate Python Programming", "P9 (9:00-10:00) - Data Structures Fundamentals", "P10 (10:00-11:00) - Quantitative Skills", "P11 (11:00-12:00) - Project Hour", "P12 (12:00-1:00) - Library Research", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Peer Code Review"],
            "Wednesday": ["P8 (8:00-9:00) - LIB143-2B Intermediate Python Programming", "P9 (9:00-10:00) - Quantitative Skills", "P10 (10:00-11:00) - Data Structures Fundamentals", "P11 (11:00-12:00) - Python Lab", "P12 (12:00-1:00) - Communication Workshop", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Mentor Hour"],
            "Thursday": ["P8 (8:00-9:00) - LIB143-2B Intermediate Python Programming", "P9 (9:00-10:00) - Data Structures Fundamentals", "P10 (10:00-11:00) - Quantitative Skills", "P11 (11:00-12:00) - Lab Hour", "P12 (12:00-1:00) - Documentation Skills", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Reflection Session"],
            "Friday": ["P8 (8:00-9:00) - LIB143-2B Intermediate Python Programming", "P9 (9:00-10:00) - Quantitative Skills", "P10 (10:00-11:00) - Data Structures Fundamentals", "P11 (11:00-12:00) - Mini Quiz", "P12 (12:00-1:00) - Open Lab", "P13 (1:00-2:00) - Weekly Tutorial", "P14 (2:00-3:00) - Weekly Review"],
        },
        "3": {
            "Monday": ["P8 (8:00-9:00) - LIB231-3A Postcolonial Studies", "P9 (9:00-10:00) - Theory Seminar", "P10 (10:00-11:00) - Academic Writing", "P11 (11:00-12:00) - Text Analysis Lab", "P12 (12:00-1:00) - Guided Reading", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Mentor Connect"],
            "Tuesday": ["P8 (8:00-9:00) - LIB231-3A Postcolonial Studies", "P9 (9:00-10:00) - Theory Seminar", "P10 (10:00-11:00) - Academic Writing", "P11 (11:00-12:00) - Discussion Circle", "P12 (12:00-1:00) - Library Hour", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Seminar Prep"],
            "Wednesday": ["P8 (8:00-9:00) - LIB231-3A Postcolonial Studies", "P9 (9:00-10:00) - Text Analysis Lab", "P10 (10:00-11:00) - Theory Seminar", "P11 (11:00-12:00) - Writing Studio", "P12 (12:00-1:00) - Peer Review", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Project Guidance"],
            "Thursday": ["P8 (8:00-9:00) - LIB231-3A Postcolonial Studies", "P9 (9:00-10:00) - Theory Seminar", "P10 (10:00-11:00) - Academic Writing", "P11 (11:00-12:00) - Workshop Hour", "P12 (12:00-1:00) - Reading Hour", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Faculty Interaction"],
            "Friday": ["P8 (8:00-9:00) - LIB231-3A Postcolonial Studies", "P9 (9:00-10:00) - Text Analysis Lab", "P10 (10:00-11:00) - Theory Seminar", "P11 (11:00-12:00) - Weekly Colloquium", "P12 (12:00-1:00) - Reflection Journal", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Weekly Review"],
        },
        "4": {
            "Monday": ["P8 (8:00-9:00) - LIB243-4A Social Entrepreneurship", "P9 (9:00-10:00) - Venture Design Basics", "P10 (10:00-11:00) - Impact Metrics", "P11 (11:00-12:00) - Fieldwork Planning", "P12 (12:00-1:00) - Community Mapping", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Mentoring"],
            "Tuesday": ["P8 (8:00-9:00) - LIB243-4A Social Entrepreneurship", "P9 (9:00-10:00) - Venture Design Basics", "P10 (10:00-11:00) - Impact Metrics", "P11 (11:00-12:00) - Workshop Lab", "P12 (12:00-1:00) - Field Journal", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Team Sprint"],
            "Wednesday": ["P8 (8:00-9:00) - LIB243-4A Social Entrepreneurship", "P9 (9:00-10:00) - Impact Metrics", "P10 (10:00-11:00) - Venture Design Basics", "P11 (11:00-12:00) - Studio Hour", "P12 (12:00-1:00) - Documentation", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Faculty Clinic"],
            "Thursday": ["P8 (8:00-9:00) - LIB243-4A Social Entrepreneurship", "P9 (9:00-10:00) - Venture Design Basics", "P10 (10:00-11:00) - Impact Metrics", "P11 (11:00-12:00) - Case Review", "P12 (12:00-1:00) - Outreach Planning", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Reflection"],
            "Friday": ["P8 (8:00-9:00) - LIB243-4A Social Entrepreneurship", "P9 (9:00-10:00) - Impact Metrics", "P10 (10:00-11:00) - Venture Design Basics", "P11 (11:00-12:00) - Weekly Pitch", "P12 (12:00-1:00) - Field Debrief", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Weekly Review"],
        },
        "5": {
            "Monday": ["P8 (8:00-9:00) - LIB351-5A Public Policy Lab", "P9 (9:00-10:00) - LIB362-5B Leadership Praxis", "P10 (10:00-11:00) - Policy Design Studio", "P11 (11:00-12:00) - Leadership Casework", "P12 (12:00-1:00) - Data for Policy", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Mentoring"],
            "Tuesday": ["P8 (8:00-9:00) - LIB351-5A Public Policy Lab", "P9 (9:00-10:00) - LIB362-5B Leadership Praxis", "P10 (10:00-11:00) - Policy Design Studio", "P11 (11:00-12:00) - Simulations", "P12 (12:00-1:00) - Collaborative Lab", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Team Review"],
            "Wednesday": ["P8 (8:00-9:00) - LIB351-5A Public Policy Lab", "P9 (9:00-10:00) - LIB362-5B Leadership Praxis", "P10 (10:00-11:00) - Policy Communication", "P11 (11:00-12:00) - Leadership Lab", "P12 (12:00-1:00) - Documentation", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Faculty Clinic"],
            "Thursday": ["P8 (8:00-9:00) - LIB351-5A Public Policy Lab", "P9 (9:00-10:00) - LIB362-5B Leadership Praxis", "P10 (10:00-11:00) - Policy Design Studio", "P11 (11:00-12:00) - Workshop", "P12 (12:00-1:00) - Project Sprint", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Reflection Hour"],
            "Friday": ["P8 (8:00-9:00) - LIB351-5A Public Policy Lab", "P9 (9:00-10:00) - LIB362-5B Leadership Praxis", "P10 (10:00-11:00) - Policy Communication", "P11 (11:00-12:00) - Weekly Colloquium", "P12 (12:00-1:00) - Open Lab", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Weekly Review"],
        },
        "6": {
            "Monday": ["P8 (8:00-9:00) - LIB471-6A Applied Research Colloquium", "P9 (9:00-10:00) - Capstone Writing Studio", "P10 (10:00-11:00) - Research Methods Review", "P11 (11:00-12:00) - Dissertation Supervision", "P12 (12:00-1:00) - Publication Clinic", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Mentoring"],
            "Tuesday": ["P8 (8:00-9:00) - LIB471-6A Applied Research Colloquium", "P9 (9:00-10:00) - Capstone Writing Studio", "P10 (10:00-11:00) - Research Methods Review", "P11 (11:00-12:00) - Peer Research Forum", "P12 (12:00-1:00) - Career Readiness", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Project Check-in"],
            "Wednesday": ["P8 (8:00-9:00) - LIB471-6A Applied Research Colloquium", "P9 (9:00-10:00) - Research Methods Review", "P10 (10:00-11:00) - Capstone Writing Studio", "P11 (11:00-12:00) - Presentation Lab", "P12 (12:00-1:00) - Documentation", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Faculty Clinic"],
            "Thursday": ["P8 (8:00-9:00) - LIB471-6A Applied Research Colloquium", "P9 (9:00-10:00) - Capstone Writing Studio", "P10 (10:00-11:00) - Research Methods Review", "P11 (11:00-12:00) - Viva Practice", "P12 (12:00-1:00) - Portfolio Building", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Reflection"],
            "Friday": ["P8 (8:00-9:00) - LIB471-6A Applied Research Colloquium", "P9 (9:00-10:00) - Research Methods Review", "P10 (10:00-11:00) - Capstone Writing Studio", "P11 (11:00-12:00) - Weekly Colloquium", "P12 (12:00-1:00) - Open Supervision", "P13 (1:00-2:00) - Tutorial", "P14 (2:00-3:00) - Weekly Review"],
        },
    },
    "events": [
        {"date": "9 Mar 2026", "title": "Valedictory", "venue": "Mini Audi"},
        {"date": "10 Mar 2026", "title": "Interdisciplinary Research Symposium", "venue": "Humanities Block"},
        {"date": "24-29 Mar 2026", "title": "Commencement of immersion"},
    ],
    "announcements": [
        "Semester registration closes on 18 March 2026.",
        "Applications open for summer international exchange.",
        "Call for papers: IKIC",
    ],
    "research_projects": [
        "City Memory Mapping (Digital Archive)",
        "Ethics of AI in Civic Life",
        "Language, Migration, and Identity",
    ],
    "clubs": [
        "ECHO Magazine Club",
        "Media Committee",
        "Documentation Committee",
        "GR and Logistics Committee",
        "Events Committee",
        "SDG and Community Outreach Cell",
        "Performative Arts Club",
    ],
    "scholarships": [
        "Merit Scholarship for top 5% students",
        "Need-based Liberal Arts Access Grant",
        "Research Travel Mini-Grant",
    ],
    "resources": [
        {"name": "Student Handbook", "type": "PDF"},
        {"name": "Academic Calendar 2026", "type": "PDF"},
        {"name": "Internship Guide", "type": "PDF"},
    ],
    "testimonials": [
        {
            "name": "Pranati R Narain",
            "text": "Studying a combination of history and economics or political thought with coding is what prepares for a future that is becoming increasingly rooted in multidisciplinary and interdisciplinary requirements.",
        },
        {"name": "Aaron Manohar Chand", "text": "Faculty mentoring helped me transition confidently into public policy research."},
    ],
    "faq": [
        {
            "q": "How is Liberal Arts different from a single-discipline degree?",
            "a": "It combines humanities, social sciences, communication, and research methods to build broad analytical ability.",
        },
        {
            "q": "Are internships mandatory?",
            "a": "Yes, students complete internships and field projects as part of experiential learning credits.",
        },
        {
            "q": "Can students choose electives from other departments?",
            "a": "Yes, interdisciplinary electives are available based on seat availability and prerequisites.",
        },
    ],
}

MANAGED_TABLES = {
    "courses": ["code", "name", "credits", "semester", "category"],
    "students": ["name", "roll_no", "year", "mentor"],
    "faculty": ["name", "designation", "specialization"],
    "placements": ["year", "company", "role", "package"],
    "announcements": ["content"],
    "events": ["event_date", "title", "venue"],
    "achievements": ["content"],
    "gallery": ["title", "caption", "url"],
    "semester_offerings": ["semester_label", "course_code"],
    "timetable": ["semester", "day", "class_text"],
}


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def table_empty(conn, table_name):
    count = conn.execute(f"SELECT COUNT(*) AS count FROM {table_name}").fetchone()["count"]
    return count == 0


def init_db():
    with get_db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS gallery (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                caption TEXT NOT NULL,
                url TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                credits INTEGER NOT NULL,
                semester INTEGER NOT NULL,
                category TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                roll_no TEXT UNIQUE NOT NULL,
                year TEXT NOT NULL,
                mentor TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS placements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                year INTEGER NOT NULL,
                company TEXT NOT NULL,
                role TEXT NOT NULL,
                package TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS semester_offerings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                semester_label TEXT NOT NULL,
                course_code TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS faculty (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                designation TEXT NOT NULL,
                specialization TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS achievements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS timetable (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                semester INTEGER NOT NULL,
                day TEXT NOT NULL,
                class_text TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_date TEXT NOT NULL,
                title TEXT NOT NULL,
                venue TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS announcements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS research_projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS clubs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS scholarships (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS resources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS testimonials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                text TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS faq (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                answer TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS student_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                roll_no TEXT NOT NULL,
                program TEXT NOT NULL,
                password_hash TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS admin_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS contact_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS admissions_referrals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT NOT NULL UNIQUE,
                city TEXT NOT NULL,
                program TEXT NOT NULL,
                referral_code TEXT NOT NULL UNIQUE,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

        conn.execute("DELETE FROM gallery")
        conn.executemany("INSERT INTO gallery (title, caption, url) VALUES (?, ?, ?)", [(p["title"], p["caption"], p["url"]) for p in SEED_DATA["photos"]])
        conn.execute("DELETE FROM courses")
        conn.executemany("INSERT INTO courses (code, name, credits, semester, category) VALUES (?, ?, ?, ?, ?)", [(c["code"], c["name"], c["credits"], c["semester"], c["category"]) for c in SEED_DATA["courses"]])
        if table_empty(conn, "students"):
            conn.executemany("INSERT INTO students (name, roll_no, year, mentor) VALUES (?, ?, ?, ?)", [(s["name"], s["roll_no"], s["year"], s["mentor"]) for s in SEED_DATA["students"]])
        if table_empty(conn, "placements"):
            conn.executemany("INSERT INTO placements (year, company, role, package) VALUES (?, ?, ?, ?)", [(p["year"], p["company"], p["role"], p["package"]) for p in SEED_DATA["placements"]])
        conn.execute("DELETE FROM semester_offerings")
        offerings = []
        for semester, codes in SEED_DATA["semester_offerings"].items():
            for code in codes:
                offerings.append((semester, code))
        conn.executemany("INSERT INTO semester_offerings (semester_label, course_code) VALUES (?, ?)", offerings)
        conn.execute("DELETE FROM faculty")
        conn.executemany("INSERT INTO faculty (name, designation, specialization) VALUES (?, ?, ?)", [(f["name"], f["designation"], f["specialization"]) for f in SEED_DATA["faculty"]])
        if table_empty(conn, "achievements"):
            conn.executemany("INSERT INTO achievements (content) VALUES (?)", [(a,) for a in SEED_DATA["achievements"]])
        conn.execute("DELETE FROM timetable")
        rows = []
        for sem, days in SEED_DATA["timetable"].items():
            for day, classes in days.items():
                for class_text in classes:
                    rows.append((int(sem), day, class_text))
        conn.executemany("INSERT INTO timetable (semester, day, class_text) VALUES (?, ?, ?)", rows)
        if table_empty(conn, "events"):
            conn.executemany("INSERT INTO events (event_date, title, venue) VALUES (?, ?, ?)", [(e["date"], e["title"], e["venue"]) for e in SEED_DATA["events"]])
        if table_empty(conn, "announcements"):
            conn.executemany("INSERT INTO announcements (content) VALUES (?)", [(a,) for a in SEED_DATA["announcements"]])
        if table_empty(conn, "research_projects"):
            conn.executemany("INSERT INTO research_projects (title) VALUES (?)", [(r,) for r in SEED_DATA["research_projects"]])
        conn.execute("DELETE FROM clubs")
        conn.executemany("INSERT INTO clubs (name) VALUES (?)", [(c,) for c in SEED_DATA["clubs"]])
        if table_empty(conn, "scholarships"):
            conn.executemany("INSERT INTO scholarships (title) VALUES (?)", [(s,) for s in SEED_DATA["scholarships"]])
        if table_empty(conn, "resources"):
            conn.executemany("INSERT INTO resources (name, type) VALUES (?, ?)", [(r["name"], r["type"]) for r in SEED_DATA["resources"]])
        conn.execute("DELETE FROM testimonials")
        conn.executemany("INSERT INTO testimonials (name, text) VALUES (?, ?)", [(t["name"], t["text"]) for t in SEED_DATA["testimonials"]])
        if table_empty(conn, "faq"):
            conn.executemany("INSERT INTO faq (question, answer) VALUES (?, ?)", [(f["q"], f["a"]) for f in SEED_DATA["faq"]])
        if table_empty(conn, "student_users"):
            conn.execute(
                "INSERT INTO student_users (username, name, roll_no, program, password_hash) VALUES (?, ?, ?, ?, ?)",
                ("student1", "Arun K.", "LA2026-017", "B.A. Liberal Arts", generate_password_hash("liberal2026")),
            )
        if table_empty(conn, "admin_users"):
            conn.execute(
                "INSERT INTO admin_users (username, password_hash) VALUES (?, ?)",
                ("admin", generate_password_hash("admin2026")),
            )


def fetch_all(conn, query, params=()):
    return [dict(row) for row in conn.execute(query, params).fetchall()]


def get_department_data():
    with get_db() as conn:
        photos = fetch_all(conn, "SELECT id, title, caption, url FROM gallery ORDER BY id")
        courses = fetch_all(conn, "SELECT id, code, name, credits, semester, category FROM courses ORDER BY semester, code")
        students = fetch_all(conn, "SELECT id, name, roll_no, year, mentor FROM students ORDER BY roll_no")
        placements = fetch_all(conn, "SELECT id, year, company, role, package FROM placements ORDER BY year DESC, id DESC")
        faculty = fetch_all(conn, "SELECT id, name, designation, specialization FROM faculty ORDER BY name")
        achievements = [row["content"] for row in conn.execute("SELECT content FROM achievements ORDER BY id").fetchall()]
        announcements = [row["content"] for row in conn.execute("SELECT content FROM announcements ORDER BY id DESC").fetchall()]
        events = fetch_all(conn, "SELECT id, event_date AS date, title, venue FROM events ORDER BY id")
        research_projects = [row["title"] for row in conn.execute("SELECT title FROM research_projects ORDER BY id").fetchall()]
        clubs = [row["name"] for row in conn.execute("SELECT name FROM clubs ORDER BY id").fetchall()]
        scholarships = [row["title"] for row in conn.execute("SELECT title FROM scholarships ORDER BY id").fetchall()]
        resources = fetch_all(conn, "SELECT id, name, type FROM resources ORDER BY id")
        testimonials = fetch_all(conn, "SELECT id, name, text FROM testimonials ORDER BY id")
        faq = [
            {"q": row["question"], "a": row["answer"]}
            for row in conn.execute("SELECT question, answer FROM faq ORDER BY id").fetchall()
        ]

        semester_offerings = {}
        for row in conn.execute("SELECT semester_label, course_code FROM semester_offerings ORDER BY id").fetchall():
            semester_offerings.setdefault(row["semester_label"], []).append(row["course_code"])

        timetable = {}
        for row in conn.execute("SELECT semester, day, class_text FROM timetable ORDER BY semester, id").fetchall():
            sem = str(row["semester"])
            timetable.setdefault(sem, {}).setdefault(row["day"], []).append(row["class_text"])

        return {
            "photos": photos,
            "courses": courses,
            "students": students,
            "placements": placements,
            "semester_offerings": semester_offerings,
            "faculty": faculty,
            "achievements": achievements,
            "timetable": timetable,
            "events": events,
            "announcements": announcements,
            "research_projects": research_projects,
            "clubs": clubs,
            "scholarships": scholarships,
            "resources": resources,
            "testimonials": testimonials,
            "faq": faq,
        }


def login_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if "student_user" not in session:
            flash("Please log in to access the student portal.", "warning")
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)

    return wrapped_view


def admin_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if "admin_user" not in session:
            flash("Admin login required.", "warning")
            return redirect(url_for("admin_login"))
        return view_func(*args, **kwargs)

    return wrapped_view


@app.route("/")
def home():
    return render_template("index.html", data=get_department_data())


@app.route("/about")
def about_page():
    return render_template("about.html", data=get_department_data())


@app.route("/academics")
def academics_page():
    return render_template("academics.html", data=get_department_data())


@app.route("/admissions", methods=["GET", "POST"])
def admissions_page():
    admission_code = None
    applicant_name = None

    if request.method == "POST":
        applicant_name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        city = request.form.get("city", "").strip()
        program = "B.A. Liberal Arts"

        email_ok = re.fullmatch(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email or "") is not None
        normalized_phone = re.sub(r"\D", "", phone)
        if len(normalized_phone) == 12 and normalized_phone.startswith("91"):
            normalized_phone = normalized_phone[2:]
        phone_ok = len(normalized_phone) == 10 and normalized_phone.isdigit()

        if not all([applicant_name, email, phone, city]):
            flash("Please fill in all admission details to continue.", "warning")
        elif not email_ok:
            flash("Please enter a valid email address.", "warning")
        elif not phone_ok:
            flash("Please enter a valid 10-digit phone number.", "warning")
        else:
            admission_code = f"CU-LA-{secrets.token_hex(3).upper()}"
            try:
                with get_db() as conn:
                    conn.execute(
                        """
                        INSERT INTO admissions_referrals (name, email, phone, city, program, referral_code)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (applicant_name, email, normalized_phone, city, program, admission_code),
                    )
                flash("Admission profile created successfully.", "success")
            except sqlite3.IntegrityError:
                admission_code = None
                flash("Duplicate entry detected. This email or phone is already registered.", "danger")

    return render_template("admissions.html", data=get_department_data(), admission_code=admission_code, applicant_name=applicant_name)


@app.route("/research")
def research_page():
    return render_template("research.html", data=get_department_data())


@app.route("/collections")
def collections_page():
    return render_template("collections.html", data=get_department_data())


@app.route("/news")
def news_page():
    return render_template("news.html", data=get_department_data())


@app.route("/contact-us")
def contact_page():
    return render_template("contact_page.html", data=get_department_data())


@app.route("/api/timetable")
def api_timetable():
    semester = request.args.get("semester", "1")
    day = request.args.get("day", "Monday")

    with get_db() as conn:
        classes = [
            row["class_text"]
            for row in conn.execute(
                "SELECT class_text FROM timetable WHERE semester = ? AND day = ? ORDER BY id",
                (semester, day),
            ).fetchall()
        ]

    return jsonify({"semester": semester, "day": day, "classes": classes})


@app.route("/contact", methods=["POST"])
def contact():
    name = request.form.get("name", "Visitor").strip()
    email = request.form.get("email", "").strip()
    message = request.form.get("message", "").strip()

    with get_db() as conn:
        conn.execute(
            "INSERT INTO contact_messages (name, email, message) VALUES (?, ?, ?)",
            (name or "Visitor", email, message),
        )

    flash(f"Thank you, {name or 'Visitor'}. Your message has been received by the department office.", "success")
    return redirect(url_for("home") + "#contact")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        with get_db() as conn:
            user = conn.execute("SELECT * FROM student_users WHERE username = ?", (username,)).fetchone()

        if user and check_password_hash(user["password_hash"], password):
            session["student_user"] = user["username"]
            flash("Login successful. Welcome to the student portal.", "success")
            return redirect(url_for("student_portal"))

        flash("Invalid credentials. Try student1 / liberal2026 for demo access.", "danger")

    return render_template("login.html")


@app.route("/student-portal")
@login_required
def student_portal():
    username = session.get("student_user")
    with get_db() as conn:
        user = conn.execute(
            "SELECT username, name, roll_no, program FROM student_users WHERE username = ?",
            (username,),
        ).fetchone()

    if not user:
        session.pop("student_user", None)
        flash("Session expired. Please login again.", "warning")
        return redirect(url_for("login"))

    return render_template("student_portal.html", student=dict(user), data=get_department_data())


@app.route("/logout")
@login_required
def logout():
    session.pop("student_user", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        with get_db() as conn:
            admin = conn.execute("SELECT * FROM admin_users WHERE username = ?", (username,)).fetchone()

        if admin and check_password_hash(admin["password_hash"], password):
            session["admin_user"] = admin["username"]
            flash("Admin login successful.", "success")
            return redirect(url_for("admin_dashboard"))

        flash("Invalid admin credentials. Demo: admin / admin2026", "danger")

    return render_template("admin_login.html")


@app.route("/admin/logout")
@admin_required
def admin_logout():
    session.pop("admin_user", None)
    flash("Admin logged out.", "info")
    return redirect(url_for("home"))


@app.route("/admin")
@admin_required
def admin_dashboard():
    with get_db() as conn:
        admin_data = {
            "courses": fetch_all(conn, "SELECT * FROM courses ORDER BY semester, code"),
            "students": fetch_all(conn, "SELECT * FROM students ORDER BY roll_no"),
            "faculty": fetch_all(conn, "SELECT * FROM faculty ORDER BY name"),
            "placements": fetch_all(conn, "SELECT * FROM placements ORDER BY year DESC, id DESC"),
            "announcements": fetch_all(conn, "SELECT * FROM announcements ORDER BY id DESC"),
            "events": fetch_all(conn, "SELECT * FROM events ORDER BY id DESC"),
            "achievements": fetch_all(conn, "SELECT * FROM achievements ORDER BY id DESC"),
            "gallery": fetch_all(conn, "SELECT * FROM gallery ORDER BY id DESC"),
            "semester_offerings": fetch_all(conn, "SELECT * FROM semester_offerings ORDER BY id DESC"),
            "timetable": fetch_all(conn, "SELECT * FROM timetable ORDER BY semester, id DESC"),
        }

    return render_template("admin.html", data=admin_data)


@app.route("/admin/add/<table>", methods=["POST"])
@admin_required
def admin_add(table):
    if table not in MANAGED_TABLES:
        flash("Invalid table selection.", "danger")
        return redirect(url_for("admin_dashboard"))

    fields = MANAGED_TABLES[table]
    values = [request.form.get(field, "").strip() for field in fields]

    if any(value == "" for value in values):
        flash("All fields are required.", "warning")
        return redirect(url_for("admin_dashboard"))

    if table in {"courses", "timetable"}:
        try:
            values[fields.index("semester")] = int(values[fields.index("semester")])
        except (ValueError, IndexError):
            flash("Semester must be a number.", "danger")
            return redirect(url_for("admin_dashboard"))

    if table == "courses":
        try:
            values[fields.index("credits")] = int(values[fields.index("credits")])
        except ValueError:
            flash("Credits must be a number.", "danger")
            return redirect(url_for("admin_dashboard"))

    if table == "placements":
        try:
            values[fields.index("year")] = int(values[fields.index("year")])
        except ValueError:
            flash("Year must be a number.", "danger")
            return redirect(url_for("admin_dashboard"))

    placeholders = ", ".join(["?" for _ in fields])
    field_sql = ", ".join(fields)

    try:
        with get_db() as conn:
            conn.execute(f"INSERT INTO {table} ({field_sql}) VALUES ({placeholders})", values)
        flash(f"Added new record to {table}.", "success")
    except sqlite3.IntegrityError:
        flash("Could not add record. A unique field already exists.", "danger")

    return redirect(url_for("admin_dashboard"))


@app.route("/admin/delete/<table>/<int:item_id>", methods=["POST"])
@admin_required
def admin_delete(table, item_id):
    if table not in MANAGED_TABLES:
        flash("Invalid table selection.", "danger")
        return redirect(url_for("admin_dashboard"))

    with get_db() as conn:
        conn.execute(f"DELETE FROM {table} WHERE id = ?", (item_id,))

    flash(f"Deleted record #{item_id} from {table}.", "info")
    return redirect(url_for("admin_dashboard"))


init_db()


if __name__ == "__main__":
    app.run(debug=True, use_reloader=True)
