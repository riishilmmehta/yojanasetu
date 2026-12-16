"""
init_db.py
Creates schemes.db (SQLite) and loads sample Gujarat scheme records.

NOTE: Sample data for demo/testing only. Replace with verified figures
from official sources before this becomes the real submission.
"""

import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schemes.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS schemes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT,
    education_level TEXT,
    income_limit INTEGER,
    min_marks REAL,
    benefits TEXT,
    documents TEXT,
    official_link TEXT,
    link_status TEXT DEFAULT 'Unchecked'
);
"""

ANNOUNCEMENTS_SCHEMA = """
CREATE TABLE IF NOT EXISTS announcements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""

SAMPLE_ANNOUNCEMENTS = [
    "🆕 MYSY applications for this academic year are now open — apply before the deadline.",
    "📢 NMMS exam dates announced — check the official site for your district's schedule.",
    "🎓 New scholarship added: Diploma Engineering Scholarship Scheme — check eligibility above.",
    "⚠️ Reminder: keep your income and caste certificates updated before applying.",
]

SAMPLE_SCHEMES = [
    ("Mukhyamantri Yuva Swavalamban Yojana (MYSY)", "All", "UG", 600000, 80.0,
     "Tuition fee reimbursement, hostel/exam fee support for meritorious students",
     "Income certificate, 12th marksheet, Aadhaar, bank passbook", "https://mysy.guj.nic.in/"),
    ("Post Matric Scholarship for SC Students", "SC", "UG", 250000, 50.0,
     "Full tuition fee + maintenance allowance",
     "Caste certificate, income certificate, previous marksheet, bank passbook", "https://digitalgujarat.gov.in/"),
    ("Post Matric Scholarship for ST Students", "ST", "UG", 250000, 50.0,
     "Full tuition fee + maintenance allowance",
     "Caste certificate, income certificate, previous marksheet, bank passbook", "https://digitalgujarat.gov.in/"),
    ("OBC Scholarship Scheme", "OBC", "UG", 150000, 60.0,
     "Tuition fee reimbursement up to prescribed limit",
     "Non-creamy layer certificate, income certificate, marksheet", "https://digitalgujarat.gov.in/"),
    ("National Means-cum-Merit Scholarship (NMMS)", "All", "School", 350000, 55.0,
     "Annual scholarship of INR 12,000 for meritorious students from economically weaker sections",
     "Income certificate, school ID, marksheet", "https://scholarships.gov.in/"),
    ("Digital Gujarat Scholarship for Minority Students", "Minority", "UG", 200000, 50.0,
     "Tuition and maintenance allowance for minority community students",
     "Minority community certificate, income certificate, marksheet", "https://digitalgujarat.gov.in/"),
    ("Swami Vivekananda Scholarship (General/EWS)", "General", "UG", 450000, 70.0,
     "Merit-based tuition fee support for general/EWS category students",
     "Income certificate, EWS certificate (if applicable), marksheet", "https://digitalgujarat.gov.in/"),
    ("Gujarat PG Scholarship for Professional Courses", "All", "PG", 800000, 60.0,
     "Partial tuition fee reimbursement for postgraduate professional courses",
     "Admission proof, income certificate, UG marksheet", "https://mysy.guj.nic.in/"),
    ("Diploma Engineering Scholarship Scheme", "All", "Diploma", 400000, 55.0,
     "Partial tuition fee support for diploma engineering students",
     "Income certificate, SSC marksheet, admission proof", "https://digitalgujarat.gov.in/"),
    ("Girl Child Education Incentive Scheme", "All", "School", 300000, 45.0,
     "One-time cash incentive to encourage girls to continue education",
     "Birth certificate, income certificate, school enrollment proof", "https://digitalgujarat.gov.in/"),
    ("Divyang (Disability) Student Scholarship", "All", "UG", 500000, 40.0,
     "Fee reimbursement and monthly stipend for students with disabilities",
     "Disability certificate, income certificate, marksheet", "https://digitalgujarat.gov.in/"),
    ("Sports Talent Scholarship Gujarat", "All", "UG", 600000, 45.0,
     "Financial support for state/national level sports achievers",
     "Sports achievement certificates, income certificate, marksheet", "https://sportsauthorityofgujarat.org/"),
]


def build(conn):
    """Create the schema and seed data on an already-open connection.
    Used both by main() (standalone CLI run) and by matching_engine's
    self-healing get_conn() (automatic, from any page)."""
    cur = conn.cursor()
    cur.execute(SCHEMA)
    cur.execute("DELETE FROM schemes")
    cur.executemany(
        """INSERT INTO schemes
           (name, category, education_level, income_limit, min_marks,
            benefits, documents, official_link)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        SAMPLE_SCHEMES,
    )

    cur.execute(ANNOUNCEMENTS_SCHEMA)
    cur.execute("SELECT COUNT(*) FROM announcements")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO announcements (text) VALUES (?)",
            [(a,) for a in SAMPLE_ANNOUNCEMENTS],
        )
    conn.commit()


def ensure_announcements(conn):
    """Create + seed the announcements table only if missing — does NOT
    touch the schemes table, so it's safe to call on every connection
    without wiping admin edits to schemes."""
    cur = conn.cursor()
    cur.execute(ANNOUNCEMENTS_SCHEMA)
    cur.execute("SELECT COUNT(*) FROM announcements")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO announcements (text) VALUES (?)",
            [(a,) for a in SAMPLE_ANNOUNCEMENTS],
        )
    conn.commit()


def main():
    conn = sqlite3.connect(DB_PATH)
    build(conn)
    conn.close()
    print(f"Loaded {len(SAMPLE_SCHEMES)} sample schemes into {DB_PATH}")


if __name__ == "__main__":
    main()
