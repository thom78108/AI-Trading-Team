from mcp.server.fastmcp import FastMCP
from database import write_log, read_log, write_market, read_market  # <-- your file above

mcp = FastMCP("database_server")

# -----------------------------
# Tools
# -----------------------------
@mcp.tool()
async def log_message(type: str, message: str) -> str:
    """Write a log entry (strategy decisions, errors, notes)."""
    write_log(type, message)
    return f"Logged: {type} - {message}"

@mcp.tool()
async def get_logs(last_n: int = 10) -> list[tuple]:
    """Retrieve the most recent log entries."""
    return read_log(last_n=last_n)

@mcp.tool()
async def cache_market(date: str, data: dict) -> str:
    """Store market data snapshot in cache."""
    write_market(date, data)
    return f"Market data for {date} cached."

@mcp.tool()
async def get_market(date: str) -> dict | None:
    """Retrieve cached market data for a date."""
    return read_market(date)

# -----------------------------
# Resources
# -----------------------------
@mcp.resource("db://logs/recent")
async def read_logs_resource() -> str:
    """Expose recent logs as a resource."""
    logs = read_log(5)
    return str(logs)

@mcp.resource("db://market/today")
async def read_market_resource() -> str:
    """Expose today’s cached market snapshot."""
    from datetime import datetime
    today = datetime.now().date().strftime("%Y-%m-%d")
    data = read_market(today)
    return str(data) if data else "No data cached for today."

# -----------------------------
# Run MCP server
# -----------------------------
if __name__ == "__main__":
    mcp.run(transport="stdio")
