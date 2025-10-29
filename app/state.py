# app/state.py
from __future__ import annotations
import json, threading, time
from pathlib import Path
from typing import Any, Dict, Optional

_STATE_FILE = Path(".runtime_state.json")
_LOCK = threading.Lock()

_DEFAULT = {
    "last_run_ts": None,
    "last_interval_min": None,
    "status": "idle",  # idle | running | paused | error
    "error": None,
    "last_research_md": "",
    "last_trader_summary_md": "",
    "account_report": {},       # dict from Alpaca report
    "positions": [],            # list of positions
    "recent_logs": [],          # [ (ts, type, msg), ... ]
}

def _read_file() -> Dict[str, Any]:
    if _STATE_FILE.exists():
        try:
            return json.loads(_STATE_FILE.read_text())
        except Exception:
            pass
    return _DEFAULT.copy()

def _write_file(state: Dict[str, Any]) -> None:
    tmp = json.dumps(state, indent=2)
    _STATE_FILE.write_text(tmp)

def get_state() -> Dict[str, Any]:
    with _LOCK:
        return _read_file()

def update_state(**kwargs) -> Dict[str, Any]:
    with _LOCK:
        state = _read_file()
        state.update(kwargs)
        _write_file(state)
        return state

def append_log(entry: tuple) -> None:
    with _LOCK:
        s = _read_file()
        logs = s.get("recent_logs", [])
        logs.append(entry)
        # Keep last 200
        s["recent_logs"] = logs[-200:]
        _write_file(s)

def mark_running():
    update_state(status="running", error=None)

def mark_paused():
    update_state(status="paused")

def mark_idle():
    update_state(status="idle")

def mark_error(msg: str):
    update_state(status="error", error=msg)

def now_ts() -> float:
    return time.time()
