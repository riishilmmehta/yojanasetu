"""
matching_engine.py
Eligibility filtering, matching score, TF-IDF based NLP smart search,
link liveness checking, and simple CRUD helpers for the admin dashboard.
"""

import os
import sqlite3
import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Absolute path next to this file, so it resolves the same way no matter
# which page/script is the current entry point or what the cwd is.
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "schemes.db")


# ---------- basic data access ----------

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    _ensure_schema(conn)
    return conn


def _ensure_schema(conn):
    """Self-healing: build the schema + seed data if the schemes table
    doesn't exist yet. Runs on every connection, from any page, so no
    single 'entry point' script has to run first."""
    import init_db
    row = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='schemes'"
    ).fetchone()
    if row is None:
        init_db.build(conn)
    else:
        # schemes exists; still make sure announcements exists too,
        # without touching schemes (so admin edits are never reset).
        init_db.ensure_announcements(conn)


# ---------- announcements (news ticker) ----------

def get_announcements():
    conn = get_conn()
    rows = [dict(r) for r in conn.execute(
        "SELECT * FROM announcements ORDER BY created_at DESC"
    ).fetchall()]
    conn.close()
    return rows


def add_announcement(text):
    conn = get_conn()
    conn.execute("INSERT INTO announcements (text) VALUES (?)", (text,))
    conn.commit()
    conn.close()


def delete_announcement(announcement_id):
    conn = get_conn()
    conn.execute("DELETE FROM announcements WHERE id=?", (announcement_id,))
    conn.commit()
    conn.close()


def get_all_schemes():
    conn = get_conn()
    rows = [dict(r) for r in conn.execute("SELECT * FROM schemes").fetchall()]
    conn.close()
    return rows


def add_scheme(data):
    conn = get_conn()
    conn.execute(
        """INSERT INTO schemes
           (name, category, education_level, income_limit, min_marks,
            benefits, documents, official_link)
           VALUES (:name, :category, :education_level, :income_limit, :min_marks,
                   :benefits, :documents, :official_link)""",
        data,
    )
    conn.commit()
    conn.close()


def update_scheme(scheme_id, data):
    data["id"] = scheme_id
    conn = get_conn()
    conn.execute(
        """UPDATE schemes SET name=:name, category=:category,
           education_level=:education_level, income_limit=:income_limit,
           min_marks=:min_marks, benefits=:benefits, documents=:documents,
           official_link=:official_link WHERE id=:id""",
        data,
    )
    conn.commit()
    conn.close()


def delete_scheme(scheme_id):
    conn = get_conn()
    conn.execute("DELETE FROM schemes WHERE id=?", (scheme_id,))
    conn.commit()
    conn.close()


# ---------- eligibility + matching score ----------

def is_eligible(student, scheme):
    reasons = []
    if scheme["income_limit"] and student["income"] > scheme["income_limit"]:
        reasons.append(f"Family income exceeds limit (limit: Rs. {scheme['income_limit']:,})")
    if scheme["min_marks"] and student["marks"] < scheme["min_marks"]:
        reasons.append(f"Marks below required {scheme['min_marks']}%")
    if scheme["category"] not in ("All", student["category"]):
        reasons.append(f"Category mismatch (scheme is for {scheme['category']})")
    if scheme["education_level"] != student["education_level"]:
        reasons.append(f"Education level mismatch (scheme is for {scheme['education_level']})")
    return (len(reasons) == 0, reasons)


def compute_match_score(student, scheme):
    score = 0
    weights_total = 0
    if scheme["income_limit"]:
        headroom = 1 - (student["income"] / scheme["income_limit"])
        score += max(headroom, 0) * 40
        weights_total += 40
    if scheme["min_marks"]:
        margin = (student["marks"] - scheme["min_marks"]) / 100
        score += max(margin, 0) * 40
        weights_total += 40
    if scheme["category"] == student["category"]:
        score += 20
    weights_total += 20
    if weights_total == 0:
        return 0
    return round((score / weights_total) * 100, 1)


def recommend_schemes(student):
    all_schemes = get_all_schemes()
    eligible_results, ineligible_results = [], []
    for scheme in all_schemes:
        eligible, reasons = is_eligible(student, scheme)
        if eligible:
            score = compute_match_score(student, scheme)
            eligible_results.append({**scheme, "match_score": score})
        else:
            ineligible_results.append({**scheme, "reasons": reasons})
    eligible_results.sort(key=lambda s: s["match_score"], reverse=True)
    return eligible_results, ineligible_results


# ---------- NLP smart search (TF-IDF, fully offline, no external API) ----------

def smart_search(query, top_n=5):
    schemes = get_all_schemes()
    if not schemes or not query.strip():
        return []

    corpus = [
        f"{s['name']} {s['category']} {s['education_level']} {s['benefits']} {s['documents']}"
        for s in schemes
    ]
    corpus.append(query)

    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(corpus)

    query_vec = tfidf_matrix[-1]
    scheme_vecs = tfidf_matrix[:-1]
    similarities = cosine_similarity(query_vec, scheme_vecs).flatten()

    ranked = sorted(zip(schemes, similarities), key=lambda x: x[1], reverse=True)
    results = [{**s, "relevance": round(float(sim) * 100, 1)} for s, sim in ranked[:top_n] if sim > 0]
    return results


# ---------- liveness check (same pattern as Yama AI's trusted-source verification) ----------

def check_link_liveness(timeout=5):
    """
    Pings each scheme's official_link and records whether it's reachable.
    Returns a list of dicts: {id, name, official_link, status}
    """
    conn = get_conn()
    schemes = [dict(r) for r in conn.execute("SELECT id, name, official_link FROM schemes").fetchall()]
    results = []
    for s in schemes:
        status = "Unknown"
        try:
            resp = requests.head(s["official_link"], timeout=timeout, allow_redirects=True)
            status = "Live" if resp.status_code < 400 else f"Error ({resp.status_code})"
        except requests.RequestException as e:
            status = f"Unreachable ({type(e).__name__})"
        conn.execute("UPDATE schemes SET link_status=? WHERE id=?", (status, s["id"]))
        results.append({**s, "status": status})
    conn.commit()
    conn.close()
    return results
