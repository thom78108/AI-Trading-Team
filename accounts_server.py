from mcp.server.fastmcp import FastMCP
from accounts import AlpacaAccount
import json


mcp = FastMCP("alpaca_account_server")

acct = AlpacaAccount()

# -----------------------------
# Tools
# -----------------------------
@mcp.tool()
async def get_balance() -> str:
    """Get the current cash balance in Alpaca account."""
    account = acct.get_account()
    return account["cash"]

@mcp.tool()
async def get_holdings() -> list[dict]:
    """Get all current open positions in Alpaca account."""
    return acct.get_positions()

@mcp.tool()
async def buy_shares(symbol: str, quantity: float, order_type="market", tif="day") -> dict:
    """Buy shares of a stock via Alpaca.
    
    Args:
        symbol: Stock ticker symbol
        quantity: Number of shares
        order_type: "market" or "limit"
        tif: Time in force (e.g. "day", "gtc")
    """
    return acct.buy_shares(symbol, quantity, order_type=order_type, tif=tif)

@mcp.tool()
async def sell_shares(symbol: str, quantity: float, order_type="market", tif="day") -> dict:
    """Sell shares of a stock via Alpaca.
    
    Args:
        symbol: Stock ticker symbol
        quantity: Number of shares
        order_type: "market" or "limit"
        tif: Time in force (e.g. "day", "gtc")
    """
    return acct.sell_shares(symbol, quantity, order_type=order_type, tif=tif)

@mcp.tool()
async def close_all_positions() -> dict:
    """Close all open positions (flatten portfolio)."""
    return acct.close_all_positions()

@mcp.tool()
async def get_recent_orders(status: str = "all", limit: int = 25) -> list[dict]:
    """Fetch recent Alpaca orders via MCP."""
    return acct.get_orders(status=status, limit=limit)

# -----------------------------
# Resources
# -----------------------------
@mcp.resource("accounts://alpaca/report")
async def read_account_resource() -> str:
    """Expose account summary as JSON for the UI."""
    return json.dumps(acct.report())   # ✅ convert dict → JSON string


@mcp.resource("accounts://alpaca/positions")
async def read_positions_resource() -> str:
    """Expose positions list as an MCP resource."""
    positions = acct.get_positions()
    return str(positions)

# -----------------------------
# Run MCP server
# -----------------------------
if __name__ == "__main__":
    print("🚀 Starting Alpaca MCP server...")
    mcp.run(transport="stdio")
