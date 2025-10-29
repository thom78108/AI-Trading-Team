# app/streamlit_app.py
import json
import streamlit as st
from settings import (
    APP_NAME, DEFAULT_INTERVAL_MIN, UI_AUTOREFRESH_SEC
)
from state import get_state, update_state, mark_paused, mark_idle, append_log
from ui_components import header, status_badge, account_cards, research_and_trades, logs
from scheduler import start_scheduler, stop_scheduler, trigger_once

st.set_page_config(page_title=APP_NAME, layout="wide")
header(APP_NAME, "Transparent, scheduled AI trading with MCP")

state = get_state()
status_badge(state)
st.divider()

with st.expander("Scheduler", expanded=True):
    c1, c2, c3, c4 = st.columns([1,1,1,3])
    with c1:
        interval_min = st.number_input("Interval (minutes)", min_value=1, max_value=240,
                                       value=state.get("last_interval_min") or DEFAULT_INTERVAL_MIN, step=1)
    with c2:
        start = st.button("Start / Update")
    with c3:
        pause = st.button("Pause")
    with c4:
        run_once = st.button("Run One Cycle Now")

    # Strategy (simple text for now; you can wire a dropdown of your presets)
    strategy_text = st.text_area("Strategy", value=(
        "You are a day trader who aggressively buys and sells shares based on short-term news, "
        "technical indicators, and momentum. You seek quick profits; risk tolerance is very high."
    ), height=120)

    if start:
        start_scheduler(int(interval_min), strategy_text)
        update_state(status="idle")
        append_log((0, "info", f"Scheduler started/updated to every {interval_min} min"))
        st.success(f"Scheduler set to every {interval_min} minutes.")

    if pause:
        stop_scheduler()
        mark_paused()
        st.warning("Scheduler paused.")

    if run_once:
        trigger_once(strategy_text)
        st.info("Manual cycle triggered.")

st.divider()
account_cards(get_state())
research_and_trades(get_state())
logs(get_state())

# auto refresh
from streamlit_autorefresh import st_autorefresh

st_autorefresh(interval=UI_AUTOREFRESH_SEC * 1000, key="auto-refresh")