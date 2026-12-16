"""
app.py
YojanaSetu - full demo version.
Student profile form -> eligibility + matching score, plus free-text
NLP smart search. Admin dashboard is a separate page (see pages/).

Run:
    pip install -r requirements.txt
    python init_db.py
    streamlit run app.py
"""

import os
import streamlit as st
from matching_engine import recommend_schemes, smart_search
from i18n import t

# Auto-build the database on first run (e.g. a fresh Streamlit Cloud deploy
# where schemes.db doesn't exist yet in the checked-out repo).
if not os.path.exists("schemes.db"):
    import init_db
    init_db.main()

st.set_page_config(page_title="YojanaSetu", page_icon="🎓", layout="centered")

lang_choice = st.sidebar.selectbox(
    "Language / भाषा / ભાષા", ["English", "हिंदी", "ગુજરાતી"]
)
lang_code = {"English": "en", "हिंदी": "hi", "ગુજરાતી": "gu"}[lang_choice]

st.title(t(lang_code, "app_title"))
st.caption(t(lang_code, "tagline"))

# ---------- Eligibility form ----------
with st.form("student_form"):
    col1, col2 = st.columns(2)
    with col1:
        income = st.number_input(t(lang_code, "income_label"), min_value=0, step=10000, value=200000)
        marks = st.number_input(t(lang_code, "marks_label"), min_value=0.0, max_value=100.0, step=0.5, value=75.0)
    with col2:
        category = st.selectbox(t(lang_code, "category_label"), ["General", "SC", "ST", "OBC", "Minority"])
        education_level = st.selectbox(t(lang_code, "level_label"), ["School", "Diploma", "UG", "PG"])
    submitted = st.form_submit_button(t(lang_code, "submit"))

if submitted:
    student = {"income": income, "marks": marks, "category": category, "education_level": education_level}
    eligible, ineligible = recommend_schemes(student)

    st.subheader(f"{t(lang_code, 'eligible_header')} ({len(eligible)})")
    if not eligible:
        st.info(t(lang_code, "no_results"))
    for s in eligible:
        with st.expander(f"{s['name']} — {s['match_score']}%"):
            st.write(f"**{t(lang_code, 'benefits')}:** {s['benefits']}")
            st.write(f"**{t(lang_code, 'documents')}:** {s['documents']}")
            st.write(f"**{t(lang_code, 'link')}:** {s['official_link']}")

    with st.expander(f"{t(lang_code, 'ineligible_header')} ({len(ineligible)})"):
        for s in ineligible:
            st.write(f"**{s['name']}**")
            for r in s["reasons"]:
                st.write(f"- {r}")
            st.write("---")

st.divider()

# ---------- NLP smart search ----------
st.subheader("🔎 " + t(lang_code, "search_button"))
query = st.text_input(t(lang_code, "search_label"))
if st.button(t(lang_code, "search_button")):
    results = smart_search(query)
    st.write(f"**{t(lang_code, 'search_results')}:**")
    if not results:
        st.info(t(lang_code, "no_results"))
    for r in results:
        with st.expander(f"{r['name']} — relevance {r['relevance']}%"):
            st.write(f"**{t(lang_code, 'benefits')}:** {r['benefits']}")
            st.write(f"**{t(lang_code, 'documents')}:** {r['documents']}")
            st.write(f"**{t(lang_code, 'link')}:** {r['official_link']}")

st.divider()
st.caption("Admin dashboard: see the 'Admin Dashboard' page in the sidebar.")
