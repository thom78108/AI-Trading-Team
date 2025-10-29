#!/usr/bin/env bash
set -euo pipefail

# 1) Start MCP servers in the background
(uv run accounts_server.py) & ACC_PID=$!
(uv run push_server.py) & PUSH_PID=$!
(uv run db_server.py)   & DB_PID=$!
# If not using paid polygon, start the local market MCP
(uv run market_server.py) & MKT_PID=$! || true

echo "MCP servers started. PIDs: $ACC_PID $PUSH_PID $DB_PID ${MKT_PID:-}"

# 2) Launch Streamlit UI
streamlit run app/streamlit_app.py
