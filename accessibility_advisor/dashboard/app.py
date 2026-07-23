"""Streamlit dashboard comparing accessibility score trends across scan runs.

Run with:
    streamlit run accessibility_advisor/dashboard/app.py
"""
from __future__ import annotations

import sys
from pathlib import Path

# Make the project root importable when Streamlit runs this file directly.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pandas as pd
import streamlit as st

from accessibility_advisor.config import settings
from accessibility_advisor.scoring.score_tracker import load_history

st.set_page_config(page_title="Accessibility Score Trend", layout="wide")
st.title("Accessibility Score Trend Dashboard")

runs_dir = settings.data_dir / "runs"
history = load_history(runs_dir)

if not history:
    st.info("No scan runs yet. Run `python -m accessibility_advisor.main audit <url> --label baseline` first.")
    st.stop()

df = pd.DataFrame(history)
df["started_at"] = pd.to_datetime(df["started_at"])
df = df.sort_values("started_at")

col1, col2, col3 = st.columns(3)
col1.metric("Latest score", f"{df.iloc[-1]['overall_score']}/100")
if len(df) > 1:
    delta = df.iloc[-1]["overall_score"] - df.iloc[0]["overall_score"]
    col2.metric("Change since first run", f"{delta:+.2f}")
else:
    col2.metric("Change since first run", "n/a")
col3.metric("Total runs", len(df))

st.subheader("Score over time")
st.line_chart(df.set_index("started_at")["overall_score"])

st.subheader("Run history")
st.dataframe(df[["label", "base_url", "started_at", "overall_score", "page_count", "violation_count"]])

st.subheader("Baseline vs. post-fix comparison")
labels = df["label"].unique().tolist()
c1, c2 = st.columns(2)
baseline_label = c1.selectbox("Baseline run label", labels, index=0)
latest_label = c2.selectbox("Comparison run label", labels, index=len(labels) - 1)

baseline_row = df[df["label"] == baseline_label].iloc[-1]
latest_row = df[df["label"] == latest_label].iloc[-1]

comp_df = pd.DataFrame(
    {
        "Metric": ["Overall score", "Violation count", "Pages scanned"],
        baseline_label: [baseline_row["overall_score"], baseline_row["violation_count"], baseline_row["page_count"]],
        latest_label: [latest_row["overall_score"], latest_row["violation_count"], latest_row["page_count"]],
    }
)
st.table(comp_df)

st.subheader("Remediation report")
selected_run_id = st.selectbox("View report for run", df["run_id"].tolist()[::-1])
report_path = settings.data_dir / "reports" / f"{selected_run_id}.md"
if report_path.exists():
    st.markdown(report_path.read_text(encoding="utf-8"))
else:
    st.warning("No report file found for this run.")
