🧠 AI Trading Agents

This project is a trading research + execution agent system that combines AI research agents, Alpaca trading API, MCP servers, and a Streamlit dashboard.

The system continuously (or on demand) researches market trends, evaluates strategies, and executes trades through Alpaca. It also provides a transparent dashboard for monitoring balances, holdings, research insights, and trade activity.

🚀 Project Overview

Alpaca API → Live or paper trading for account info, balances, positions, and trades.

MCP servers → Modular backend services for trading, logging, push notifications, and market data.

Streamlit UI → Dashboard for monitoring and controlling runs.

Async Agents (agents package) → AI research and trading agents that decide on trades based on your chosen strategy.

📂 Folder & File Roles
app/

streamlit_app.py → Main dashboard UI.
Displays balances, holdings, trades, research notes, and trade summaries. Lets you start the scheduler, pause, or run one cycle now.

scheduler.py → Handles background scheduling (via APScheduler).
Runs run_cycle every N minutes or triggers one cycle immediately.

agents_runner.py → Orchestration logic. Defines what happens in one cycle:

Launch MCP servers for researcher & trader

Run Researcher Agent → gathers financial insights

Fetch balances & positions via accounts_server

Run Trader Agent → makes trade decisions & executes orders

Update shared state so UI refreshes with new data

ui_components.py → Streamlit UI components (headers, metrics, research tabs, logs, etc.)

state.py → Manages shared runtime state (.runtime_state.json).
Provides get_state() and update_state() helpers.

settings.py → Configuration constants (models, cycle interval, UI autorefresh rate, MCP params).

MCP Servers (*.py at root)

Each MCP server runs as a microservice exposing tools/resources:

accounts.py → Wrapper around Alpaca REST API (balances, positions, buy, sell, flatten, report).

accounts_server.py → MCP server exposing Alpaca tools:

Tools: get_balance, get_holdings, buy_shares, sell_shares, close_all_positions

Resource: accounts://alpaca/report → JSON account summary

push_server.py → MCP server for push notifications (via Pushover). Lets trader agent notify you on trades.

db_server.py → MCP server for logging & market data cache (SQLite).

market_server.py → MCP server to fetch share prices.

database.py → SQLite wrapper (used by db_server).

alpaca_utils.py → Loads Alpaca keys from .env.

accounts_client.py → Example MCP client for testing Alpaca tools.

Other Files

requirements.txt → All dependencies (Streamlit, APScheduler, MCP, Polygon, Alpaca, etc.)

.env.example → Template for secrets. Copy to .env and add:

ALPACA_API_KEY_ID=xxx
ALPACA_API_SECRET_KEY=xxx
ALPACA_BASE_URL=https://paper-api.alpaca.markets
PUSHOVER_USER=xxx
PUSHOVER_TOKEN=xxx


run_all.sh → Helper script to start MCP servers + Streamlit UI.

⚙️ Running the System

From project root:

bash run_all.sh


This will:

Start all MCP servers in the background:

accounts_server.py (Alpaca account + trading)

push_server.py (notifications)

db_server.py (logging & cache)

market_server.py (share prices)

You’ll see:

MCP servers started. PIDs: 1234 1235 1236 1237


Launch Streamlit dashboard at:

http://localhost:8501

📊 Dashboard Features

Status Badge → Idle / Running

Controls → Start Scheduler, Pause, Run One Cycle Now

Account Metrics → Cash, Buying Power, Portfolio Value

Holdings Table → Current open positions

Tabs →

AI Research (market insights)

Trader Summary / Executed Orders

Logs → Recent cycle logs

▶️ What Each Control Does

Start / Update → Begin automatic cycles every N minutes (configured in settings.py).

Run One Cycle Now → Immediate run:

Researcher agent queries financial news / data

Trader agent reads Alpaca balances + positions

Trader agent may place trades (via MCP → Alpaca)

Push notifications sent on executed trades

Logs + state updated → UI refreshes

Pause → Stops scheduled cycles

🔔 Push Notifications

Sent via push_server.py using Pushover.

Triggered by the Trader Agent whenever it executes a trade.

Example notification:

TRADE: Bought 10 AAPL @ $190


✅ That’s the whole workflow:

run_all.sh boots the system

MCP servers provide trading + logging APIs

Agents research & trade based on strategy

Streamlit shows everything in real time