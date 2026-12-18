"""Streamlit demo for the standard-library grounding checker."""

from pathlib import Path

import pandas as pd
import streamlit as st

from grounded.checker import check


ROOT = Path(__file__).resolve().parent
EXAMPLES = {
    "Mixed example": "answer_mixed.txt",
    "Supported example": "answer_supported.txt",
    "Unsupported example": "answer_unsupported.txt",
}


def load_selected_answer() -> None:
    """Load the selected example into the answer editor."""
    filename = EXAMPLES[st.session_state["example_choice"]]
    st.session_state["answer_text"] = (ROOT / "examples" / filename).read_text(encoding="utf-8")


def verdict_color(verdict: str) -> str:
    """Return a background color for a verdict cell."""
    return {
        "supported": "background-color: #c6efce; color: #006100",
        "partial": "background-color: #ffeb9c; color: #9c6500",
        "unsupported": "background-color: #ffc7ce; color: #9c0006",
        "contradicted": "background-color: #ffc7ce; color: #9c0006",
    }.get(verdict, "")


st.set_page_config(page_title="Grounded-or-Not", page_icon="🧾", layout="wide")
st.title("Grounded-or-Not Checker")
st.caption("Compare answer claims with a reference document.")

if "reference_text" not in st.session_state:
    st.session_state["reference_text"] = (ROOT / "examples" / "policy.txt").read_text(encoding="utf-8")
if "answer_text" not in st.session_state:
    st.session_state["answer_text"] = (ROOT / "examples" / EXAMPLES["Mixed example"]).read_text(encoding="utf-8")

st.selectbox("Load example answer", options=list(EXAMPLES), key="example_choice", on_change=load_selected_answer)
reference = st.text_area("Reference", key="reference_text", height=260)
answer = st.text_area("Answer", key="answer_text", height=180)

if st.button("Check", type="primary"):
    results = check(reference, answer)
    rows = [
        {
            "claim": result.claim,
            "verdict": result.verdict,
            "reason": result.reason,
            "score": f"{result.score:.2f}",
            "evidence": (
                "—"
                if result.verdict == "unsupported" and result.score < 0.3
                else result.evidence or "—"
            ),
        }
        for result in results
    ]
    if rows:
        table = pd.DataFrame(rows)
        styled_table = table.style.map(verdict_color, subset=["verdict"])
        st.dataframe(
            styled_table,
            use_container_width=True,
            hide_index=True,
            column_config={
                "claim": st.column_config.TextColumn("claim", width="medium", wrap_text=True),
                "verdict": st.column_config.TextColumn("verdict", width="small", wrap_text=True),
                "reason": st.column_config.TextColumn("reason", width="large", wrap_text=True),
                "score": st.column_config.TextColumn("score", width="small"),
                "evidence": st.column_config.TextColumn("evidence", width="medium", wrap_text=True),
            },
        )
    else:
        st.info("No claims with content words were found in the answer.")
