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

import streamlit as st
from matching_engine import recommend_schemes, smart_search, get_announcements
from i18n import t

st.set_page_config(page_title="YojanaSetu", page_icon="🎓", layout="centered")

LANGUAGES = {
    "English": "en",
    "हिंदी": "hi",
    "ગુજરાતી": "gu",
    "मराठी": "mr",
    "বাংলা": "bn",
    "தமிழ்": "ta",
    "తెలుగు": "te",
    "ਪੰਜਾਬੀ": "pa",
    "اردو": "ur",
}
lang_choice = st.sidebar.selectbox("Language / भाषा", list(LANGUAGES.keys()))
lang_code = LANGUAGES[lang_choice]

# ---------- Scrolling announcement ticker (like a news channel headline bar) ----------
announcements = get_announcements()
if announcements:
    ticker_text = "    •    ".join(a["text"] for a in announcements)
    # Duplicate the text so the scroll loops without a visible gap/jump.
    st.markdown(
        f"""
        <style>
        .ticker-wrap {{
            width: 100%;
            overflow: hidden;
            background-color: #b3261e;
            padding: 8px 0;
            border-radius: 6px;
            margin-bottom: 1rem;
        }}
        .ticker-move {{
            display: inline-block;
            white-space: nowrap;
            padding-left: 100%;
            animation: ticker-scroll 35s linear infinite;
            color: white;
            font-weight: 600;
            font-size: 0.95rem;
        }}
        @keyframes ticker-scroll {{
            0%   {{ transform: translateX(0); }}
            100% {{ transform: translateX(-100%); }}
        }}
        </style>
        <div class="ticker-wrap">
            <div class="ticker-move">📰 &nbsp; {ticker_text} &nbsp; &nbsp; &nbsp; 📰 &nbsp; {ticker_text}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.title(t(lang_code, "app_title"))
st.caption(t(lang_code, "tagline"))

# Income brackets: dropdown instead of a free-typed number, so there's no
# way to enter something invalid. The eligibility check compares against
# the bracket's upper bound (the conservative choice — if a scheme's
# income limit falls inside the bracket, we treat the student as possibly
# over the limit rather than assuming the best case).
INCOME_BRACKETS = [
    ("Below ₹1,00,000", 100000),
    ("₹1,00,000 – ₹2,50,000", 250000),
    ("₹2,50,000 – ₹4,50,000", 450000),
    ("₹4,50,000 – ₹6,00,000", 600000),
    ("₹6,00,000 – ₹8,00,000", 800000),
    ("Above ₹8,00,000", 1500000),
]
INCOME_MAP = dict(INCOME_BRACKETS)

# ---------- Eligibility form ----------
with st.form("student_form"):
    col1, col2 = st.columns(2)
    with col1:
        income_label = st.selectbox(t(lang_code, "income_label"), [b[0] for b in INCOME_BRACKETS])
        income = INCOME_MAP[income_label]
        marks = st.slider(t(lang_code, "marks_label"), min_value=0, max_value=100, value=75, step=1)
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
