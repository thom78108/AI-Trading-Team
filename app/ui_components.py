# app/ui_components.py
import streamlit as st
from datetime import datetime

def header(title: str, subtitle: str = ""):
    st.title(title)
    if subtitle:
        st.caption(subtitle)

def status_badge(state: dict):
    s = state.get("status", "idle")
    col = {"idle":"gray", "running":"blue", "paused":"orange", "error":"red"}.get(s, "gray")
    st.markdown(f"**Status:** <span style='color:{col}'>{s.upper()}</span>", unsafe_allow_html=True)
    if state.get("error"):
        st.error(state["error"])
    ts = state.get("last_run_ts")
    if ts:
        t = datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")
        st.caption(f"Last cycle: {t}")

def account_cards(state: dict):
    acct = state.get("account_report") or {}
    positions = state.get("positions") or []

    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Cash", acct.get("cash", "—"))
    with c2:
        st.metric("Buying Power", acct.get("buying_power", "—"))
    with c3:
        st.metric("Portfolio Value", acct.get("portfolio_value", "—"))

    st.subheader("Holdings")
    if positions:
        st.dataframe(positions, use_container_width=True)
    else:
        st.write("_No open positions_")

def research_and_trades(state: dict):
    tab1, tab2 = st.tabs(["AI Research", "Trader Summary / Executed Orders"])
    with tab1:
        st.subheader("AI Research")
        st.markdown(state.get("last_research_md") or "_No research yet._")
    with tab2:
        st.subheader("Trader Summary / Executed Orders")
        st.markdown(state.get("last_trader_summary_md") or "_No summary yet._")


def logs(state: dict):
    st.subheader("Recent Logs")
    logs = state.get("recent_logs", [])
    if not logs:
        st.write("_No logs yet._")
        return
    rows = []
    for ts, typ, msg in reversed(logs[-100:]):
        rows.append({
            "Time": datetime.fromtimestamp(ts).strftime("%H:%M:%S"),
            "Type": typ,
            "Message": msg
        })
    st.dataframe(rows, use_container_width=True)
