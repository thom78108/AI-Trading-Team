# app/settings.py
import os
from dotenv import load_dotenv

load_dotenv(override=True)

# --- Scheduling ---
DEFAULT_INTERVAL_MIN = int(os.getenv("SCHEDULE_INTERVAL_MIN", "10"))

# --- Models (re-using your choices) ---
RESEARCHER_MODEL = os.getenv("RESEARCHER_MODEL", "gpt-4.1-mini")
TRADER_MODEL = os.getenv("TRADER_MODEL", "gpt-4o-mini")

# --- MCP servers (stdio) ---
# If you use paid Polygon, your app_py_test already branches to mcp_polygon
PAID_POLYGON = os.getenv("POLYGON_PLAN", "").lower() == "paid"
REALTIME_POLYGON = os.getenv("POLYGON_PLAN", "").lower() == "realtime"
POLYGON_API_KEY = os.getenv("POLYGON_API_KEY", "")

BRAVE_API_KEY = os.getenv("BRAVE_API_KEY", "")

TRADER_MCP_PARAMS = [
    {"command": "uv", "args": ["run", "accounts_server.py"]},
    {"command": "uv", "args": ["run", "push_server.py"]},
    {"command": "uv", "args": ["run", "db_server.py"]},
    (
        {"command": "uvx","args": ["--from", "git+https://github.com/polygon-io/mcp_polygon@master", "mcp_polygon"],
         "env": {"POLYGON_API_KEY": POLYGON_API_KEY}}
        if (PAID_POLYGON or REALTIME_POLYGON)
        else {"command": "uv", "args": ["run", "market_server.py"]}
    )
]

RESEARCHER_MCP_PARAMS = [
    {"command": "uvx", "args": ["mcp-server-fetch"]},
    {"command": "npx", "args": ["-y", "@modelcontextprotocol/server-brave-search"],
     "env": {"BRAVE_API_KEY": BRAVE_API_KEY}} if BRAVE_API_KEY else {"command": "uvx", "args": ["mcp-server-fetch"]}
]

# --- UI refresh seconds ---
UI_AUTOREFRESH_SEC = int(os.getenv("UI_AUTOREFRESH_SEC", "10"))

# --- Optional: watchdog on max turns ---
MAX_TURNS = int(os.getenv("AGENT_MAX_TURNS", "30"))

# --- App identity ---
APP_NAME = os.getenv("APP_NAME", "AI Trader – Research ↔ Decisions ↔ Trades")
