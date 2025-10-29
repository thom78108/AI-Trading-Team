import asyncio
import json
import mcp
from mcp.client.stdio import stdio_client
from mcp import StdioServerParameters

# Launch your Alpaca account server
params = StdioServerParameters(command="uv", args=["run", "accounts_server.py"], env=None)

# -----------------------
# MCP tool calls
# -----------------------
async def list_account_tools():
    """List all available MCP tools from the Alpaca account server."""
    async with stdio_client(params) as streams:
        async with mcp.ClientSession(*streams) as session:
            await session.initialize()
            tools_result = await session.list_tools()
            return [tool.name for tool in tools_result.tools]

async def call_account_tool(tool_name, tool_args=None):
    """Call a specific MCP tool with arguments."""
    async with stdio_client(params) as streams:
        async with mcp.ClientSession(*streams) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, tool_args or {})
            return result.output_text

# -----------------------
# MCP resource calls
# -----------------------
async def read_account_report():
    """Read account summary as MCP resource."""
    async with stdio_client(params) as streams:
        async with mcp.ClientSession(*streams) as session:
            await session.initialize()
            result = await session.read_resource("accounts://alpaca/report")
            return result.contents[0].text

async def read_positions():
    """Read positions list as MCP resource."""
    async with stdio_client(params) as streams:
        async with mcp.ClientSession(*streams) as session:
            await session.initialize()
            result = await session.read_resource("accounts://alpaca/positions")
            return result.contents[0].text

# -----------------------
# Example usage
# -----------------------
async def main():
    tools = await list_account_tools()
    print("Available tools:", tools)

    balance = await call_account_tool("get_balance")
    print("💵 Balance:", balance)

    positions = await call_account_tool("get_holdings")
    print("📊 Positions:", positions)

    report = await read_account_report()
    print("📋 Report:", report)

    # ⚠️ Uncomment to place real trades
    # order = await call_account_tool("buy_shares", {"symbol": "AMZN", "quantity": 1})
    # print("✅ Order:",
