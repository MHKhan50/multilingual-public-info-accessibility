import json

import streamlit as st

from accessibility import draft_phrasebook_translation, preservation_check, simplify_english

st.set_page_config(page_title="SentinelAid — Public Information Accessibility", layout="wide")
st.title("SentinelAid AI — Public Information Accessibility")
st.caption("Offline phrasebook prototype. Translation drafts require qualified human review.")

source = st.text_area(
    "Reviewed public notice (English)",
    "Please follow official instructions. Keep your family together. "
    "For help, contact the local humanitarian organisation. This information may change.",
    height=160,
)
language = st.selectbox("Draft language", ["ur", "es"], format_func=lambda x: {"ur": "Urdu", "es": "Spanish"}[x])

if st.button("Prepare accessible draft"):
    simple = simplify_english(source)
    translation = draft_phrasebook_translation(source, language)
    checks = preservation_check(source, translation["draft"])
    result = {
        "source": source,
        "plain_english": simple,
        "translation": translation,
        "preservation_check": checks,
        "disclaimer": "Draft only. Human review required before publication.",
    }
    st.session_state["access_result"] = result

result = st.session_state.get("access_result")
if result:
    st.subheader("Plain-language English")
    st.text(result["plain_english"])
    st.subheader("Translation draft")
    st.text(result["translation"]["draft"])
    st.warning("Unsupported sentences and preservation checks must be reviewed before publication.")
    st.json(
        {
            "unsupported_sentences": result["translation"]["unsupported_sentences"],
            "preservation_check": result["preservation_check"],
        }
    )
    st.download_button(
        "Download accessibility review JSON",
        json.dumps(result, ensure_ascii=False, indent=2),
        "sentinelaid_accessibility_review.json",
        "application/json",
    )
