"""Scheme Finder website.  Run:  streamlit run app.py
Nothing the user types is saved or logged: no names, Aadhaar or phone numbers are asked for."""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent / "src"))
from answer import answer  # noqa: E402
from states import STATES  # noqa: E402

st.set_page_config(page_title="Scheme Finder", page_icon="🔎")
st.title("Scheme Finder")
st.caption("Find central government schemes you **may** qualify for, from official sources.")
st.info("Don't enter your name, Aadhaar, phone number or other personal details. "
        "Nothing you type here is saved.")

with st.form("search"):
    question = st.text_area("Your question (optional)",
                            placeholder="e.g. Are there scholarships for engineering students?")
    c1, c2 = st.columns(2)
    age = c1.number_input("Age (optional)", min_value=0, max_value=120, value=None, step=1)
    state = c2.selectbox("State / UT (optional)", STATES, index=None, placeholder="Any")
    occupation = c1.text_input("Occupation (optional)", placeholder="e.g. farmer, student")
    income = c2.selectbox("Annual family income (optional)", index=None, placeholder="Any",
                          options=["Below ₹1 lakh", "₹1–2.5 lakh", "₹2.5–5 lakh",
                                   "₹5–8 lakh", "Above ₹8 lakh"])
    category = c1.selectbox("Category (optional)", ["General", "OBC", "SC", "ST", "EWS"],
                            index=None, placeholder="Any")
    submitted = st.form_submit_button("Find schemes", type="primary")

if submitted:
    if not any([question.strip(), age, state, occupation.strip(), income, category]):
        st.warning("Type a question or fill in at least one field.")
        st.stop()
    with st.spinner("Searching official scheme documents..."):
        try:
            r = answer(question.strip(), age=int(age) if age else None, state=state,
                       occupation=occupation.strip(), income=income or "",
                       category=category or "")
        except Exception:
            st.error("Something went wrong. Please try again in a minute.")
            st.stop()

    if r["dont_know"]:
        st.warning(r["message"])
    else:
        st.success(f"Found {len(r['schemes'])} scheme(s) you **may** qualify for.")
        for s in r["schemes"]:
            with st.expander(s["name"], expanded=True):
                st.markdown(f"**What it offers:** {s['what_it_offers']}")
                st.markdown(f"**Who can apply:** {s['who_can_apply']}")
                st.markdown(f"**Documents needed:** {s['documents_needed']}")
                st.markdown(f"**Why it may fit you:** {s['why_it_may_fit']}")
                st.markdown("**Official source:** " + ", ".join(
                    f"[{x['name']}]({x['url']})" for x in s["sources"]))
    st.caption(f"Answered in {r['seconds']} s.")

st.divider()
st.caption("This tool can be wrong or out of date. Always confirm eligibility on the "
           "official government website before applying. Not an official government service.")
