# app/scheduler.py
from __future__ import annotations
import asyncio, logging
from apscheduler.schedulers.background import BackgroundScheduler
from typing import Optional
from state import (
    mark_running, mark_idle, mark_error, update_state, append_log, now_ts
)
from settings import DEFAULT_INTERVAL_MIN
from agents_runner import run_cycle

log = logging.getLogger("scheduler")
_scheduler: Optional[BackgroundScheduler] = None
_job_id = "trade-cycle"

def _job(strategy_text: str):
    async def _run():
        try:
            mark_running()
            research_md, trader_md = await run_cycle(
                strategy_text=strategy_text,
                research_prompt="Find timely, tradable insights across top tech, energy, and large caps. "
                                "Surface catalysts (earnings, guidance, regulatory, M&A), risks, and momentum."
            )
            update_state(
                last_run_ts=now_ts(),
                last_research_md=research_md,
                last_trader_summary_md=trader_md,
                status="idle",
                error=None
            )
            append_log((now_ts(), "info", "Scheduled cycle completed"))
        except Exception as e:
            mark_error(str(e))
            append_log((now_ts(), "error", f"Cycle failed: {e}"))
    return _run

def start_scheduler(interval_min: int, strategy_text: str):
    global _scheduler
    if _scheduler is None:
        _scheduler = BackgroundScheduler(daemon=True)
        _scheduler.start()
    # remove previous job
    try:
        _scheduler.remove_job(_job_id)
    except Exception:
        pass
    # schedule
    _scheduler.add_job(lambda: asyncio.run(_job(strategy_text)()),
                       "interval", minutes=interval_min, id=_job_id, max_instances=1, coalesce=True)
    update_state(last_interval_min=interval_min)

def stop_scheduler():
    global _scheduler
    if _scheduler:
        try:
            _scheduler.remove_job(_job_id)
        except Exception:
            pass

def trigger_once(strategy_text: str):
# Immediate run (non-blocking for Streamlit)
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    loop.run_until_complete(_job(strategy_text)())
