"""
pages/1_Admin_Dashboard.py
Admin dashboard: view/add/edit/delete schemes, run link liveness check.
Streamlit auto-detects this as a second page when the app is run from app.py.
"""

import streamlit as st
import pandas as pd
from matching_engine import (
    get_all_schemes, add_scheme, update_scheme, delete_scheme, check_link_liveness,
    get_announcements, add_announcement, delete_announcement,
)

st.set_page_config(page_title="Admin Dashboard - YojanaSetu", page_icon="🛠️", layout="wide")
st.title("🛠️ Admin Dashboard")

tab_view, tab_add, tab_edit, tab_links, tab_news = st.tabs(
    ["📋 All Schemes", "➕ Add Scheme", "✏️ Edit / Delete", "🔗 Link Liveness Check", "📰 News Ticker"]
)

# ---------- View ----------
with tab_view:
    schemes = get_all_schemes()
    if schemes:
        df = pd.DataFrame(schemes)
        st.dataframe(df, use_container_width=True)
        st.caption(f"Total schemes: {len(schemes)}")
    else:
        st.info("No schemes in the database yet. Add one in the 'Add Scheme' tab.")

# ---------- Add ----------
with tab_add:
    with st.form("add_scheme_form", clear_on_submit=True):
        name = st.text_input("Scheme name")
        category = st.selectbox("Category", ["All", "General", "SC", "ST", "OBC", "Minority"])
        education_level = st.selectbox("Education level", ["School", "Diploma", "UG", "PG"])
        income_limit = st.number_input("Income limit (INR)", min_value=0, step=10000, value=300000)
        min_marks = st.number_input("Minimum marks (%)", min_value=0.0, max_value=100.0, step=0.5, value=50.0)
        benefits = st.text_area("Benefits")
        documents = st.text_area("Required documents")
        official_link = st.text_input("Official link (URL)")
        if st.form_submit_button("Add Scheme"):
            if name and official_link:
                add_scheme({
                    "name": name, "category": category, "education_level": education_level,
                    "income_limit": income_limit, "min_marks": min_marks,
                    "benefits": benefits, "documents": documents, "official_link": official_link,
                })
                st.success(f"Added: {name}")
            else:
                st.error("Scheme name and official link are required.")

# ---------- Edit / Delete ----------
with tab_edit:
    schemes = get_all_schemes()
    if not schemes:
        st.info("No schemes to edit yet.")
    else:
        options = {f"{s['id']} — {s['name']}": s for s in schemes}
        choice = st.selectbox("Select a scheme", list(options.keys()))
        s = options[choice]

        with st.form("edit_scheme_form"):
            name = st.text_input("Scheme name", value=s["name"])
            category = st.selectbox(
                "Category", ["All", "General", "SC", "ST", "OBC", "Minority"],
                index=["All", "General", "SC", "ST", "OBC", "Minority"].index(s["category"])
                if s["category"] in ["All", "General", "SC", "ST", "OBC", "Minority"] else 0,
            )
            education_level = st.selectbox(
                "Education level", ["School", "Diploma", "UG", "PG"],
                index=["School", "Diploma", "UG", "PG"].index(s["education_level"])
                if s["education_level"] in ["School", "Diploma", "UG", "PG"] else 0,
            )
            income_limit = st.number_input("Income limit (INR)", min_value=0, step=10000, value=int(s["income_limit"] or 0))
            min_marks = st.number_input("Minimum marks (%)", min_value=0.0, max_value=100.0, step=0.5, value=float(s["min_marks"] or 0))
            benefits = st.text_area("Benefits", value=s["benefits"] or "")
            documents = st.text_area("Required documents", value=s["documents"] or "")
            official_link = st.text_input("Official link", value=s["official_link"] or "")

            col1, col2 = st.columns(2)
            with col1:
                if st.form_submit_button("💾 Save Changes"):
                    update_scheme(s["id"], {
                        "name": name, "category": category, "education_level": education_level,
                        "income_limit": income_limit, "min_marks": min_marks,
                        "benefits": benefits, "documents": documents, "official_link": official_link,
                    })
                    st.success("Updated. Switch tabs or refresh to see changes reflected.")
            with col2:
                if st.form_submit_button("🗑️ Delete Scheme"):
                    delete_scheme(s["id"])
                    st.warning(f"Deleted: {name}. Refresh the page.")

# ---------- Liveness check ----------
with tab_links:
    st.write("Checks every scheme's official link and records whether it's currently reachable.")
    if st.button("Run liveness check now"):
        with st.spinner("Checking links..."):
            results = check_link_liveness()
        st.dataframe(pd.DataFrame(results), use_container_width=True)
        dead = [r for r in results if "Live" not in r["status"]]
        if dead:
            st.warning(f"{len(dead)} link(s) may need attention.")
        else:
            st.success("All links are live.")

# ---------- News ticker (announcements) ----------
with tab_news:
    st.write("These messages scroll across the top of the student-facing page, like a news channel headline bar.")

    with st.form("add_announcement_form", clear_on_submit=True):
        new_text = st.text_input("New announcement (e.g. 'MYSY applications open till March 31')")
        if st.form_submit_button("Add to ticker"):
            if new_text.strip():
                add_announcement(new_text.strip())
                st.success("Added.")
            else:
                st.error("Enter some text first.")

    st.divider()
    st.write("**Current ticker items:**")
    items = get_announcements()
    if not items:
        st.info("No announcements yet — the ticker won't show until you add one.")
    for item in items:
        col1, col2 = st.columns([5, 1])
        with col1:
            st.write(f"📰 {item['text']}")
        with col2:
            if st.button("🗑️ Remove", key=f"del_ann_{item['id']}"):
                delete_announcement(item["id"])
                st.warning("Removed. Refresh to update the list.")
