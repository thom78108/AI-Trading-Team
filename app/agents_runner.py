# app/agents_runner.py
from __future__ import annotations
import asyncio
import json
from datetime import datetime
from typing import Tuple, Dict, Any
from agents import Agent, Runner, trace, Tool
from agents.mcp import MCPServerStdio
from settings import (
    TRADER_MCP_PARAMS, RESEARCHER_MCP_PARAMS,
    RESEARCHER_MODEL, TRADER_MODEL, MAX_TURNS
)
from state import update_state, now_ts  # ✅ make sure we can push data to UI

async def make_mcp_servers(params_list) -> list[MCPServerStdio]:
    servers = [MCPServerStdio(p, client_session_timeout_seconds=60) for p in params_list]
    for s in servers:
        await s.connect()
    return servers

async def build_researcher(mcp_servers) -> Agent:
    instructions = (
        f"You are a financial researcher. Search widely and synthesize.\n"
        f"Use multiple sources; cite succinctly in plain text.\n"
        f"Current datetime: {datetime.now():%Y-%m-%d %H:%M:%S}\n"
    )
    return Agent(name="Researcher", instructions=instructions,
                 model=RESEARCHER_MODEL, mcp_servers=mcp_servers)

async def researcher_tool(mcp_servers) -> Tool:
    r = await build_researcher(mcp_servers)
    return r.as_tool(
        tool_name="Researcher",
        tool_description=(
            "Investigate markets or specific tickers; return concise findings "
            "and notable opportunities from fresh news and data."
        )
    )

async def build_trader(account_report: Dict[str, Any],
                       strategy_text: str,
                       trader_mcp_servers,
                       tools: list[Tool]) -> Agent:
    # Compose trader instructions with current context
    instructions = f"""
You manage Thomas's portfolio. You can check balances/positions and place trades via MCP.
Strategy:
{strategy_text}

Account snapshot (read-only context):
{account_report}

Rules:
- Only place trades that align with the strategy.
- Summarize any executed trades clearly.
- Log rationale in 3-6 bullets.
- Every time you execute a trade, also call the `push` tool with a brief message.
"""
    return Agent(
        name="Trader",
        instructions=instructions,
        tools=tools,
        mcp_servers=trader_mcp_servers,
        model=TRADER_MODEL,
    )

async def run_cycle(strategy_text: str, research_prompt: str) -> Tuple[str, str]:
    """
    Run one research + trading cycle.
    Returns (research_md, trader_md).
    """
    # 1) Connect servers
    researcher_servers = await make_mcp_servers(RESEARCHER_MCP_PARAMS)
    trader_servers = await make_mcp_servers(TRADER_MCP_PARAMS)

    # 2) Build researcher and run
    r_agent = await build_researcher(researcher_servers)
    with trace("Research"):
        r = await Runner.run(r_agent, research_prompt, max_turns=MAX_TURNS)
    research_md = r.final_output or "_No research output._"

    # 3) Get researcher as a tool for trading
    r_tool = await researcher_tool(researcher_servers)

    # 4) Pull account report via accounts_server MCP resource
    try:
        from mcp.client.stdio import stdio_client
        import mcp
        from mcp import StdioServerParameters

        acc_params = StdioServerParameters(command="uv", args=["run", "accounts_server.py"])
        async with stdio_client(acc_params) as streams:
            async with mcp.ClientSession(*streams) as session:
                await session.initialize()
                rep = await session.read_resource("accounts://alpaca/report")   # ✅ actually fetch
                try:
                    account_report = json.loads(rep.contents[0].text)           # ✅ parse JSON
                except Exception:
                    account_report = {}
    except Exception:
        account_report = {}

    # 5) Build & run trader agent (includes Researcher tool)
    t_agent = await build_trader(account_report, strategy_text, trader_servers, [r_tool])
    with trace("Trader"):
        t = await Runner.run(
            t_agent,
            "Use your tools to research and, if appropriate, trade. "
            "Return a succinct summary, executed orders, and next steps.",
            max_turns=MAX_TURNS
        )
    trader_md = t.final_output or "_No trader output._"

    # 6) Close servers
    for s in researcher_servers + trader_servers:
        try:
            await s.close()
        except Exception:
            pass

    # 7) Push results into state so Streamlit UI can show balances + logs
    update_state(
        last_run_ts=now_ts(),
        last_research_md=research_md,
        last_trader_summary_md=trader_md,
        account_report=account_report,
        positions=account_report.get("positions", []),
        status="idle",
        error=None
    )

    return research_md, trader_md
