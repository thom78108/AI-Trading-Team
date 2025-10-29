import requests
from datetime import datetime
from alpaca_utils import AlpacaConfig


class AlpacaAccount:
    """A wrapper around Alpaca account, positions, and trading functions."""

    def __init__(self):
        self.cfg = AlpacaConfig.from_env()

    # -----------------------------
    # Core account + positions
    # -----------------------------
    def get_account(self):
        """Fetch account info (cash, equity, buying power, etc)."""
        url = f"{self.cfg.base_url}/v2/account"
        resp = requests.get(url, headers=self.cfg.auth_headers(), timeout=15)
        resp.raise_for_status()
        return resp.json()

    def get_positions(self):
        """Fetch all open positions."""
        url = f"{self.cfg.base_url}/v2/positions"
        resp = requests.get(url, headers=self.cfg.auth_headers(), timeout=15)
        resp.raise_for_status()
        return resp.json()

    def get_position(self, symbol: str):
        """Fetch a specific position for a ticker."""
        url = f"{self.cfg.base_url}/v2/positions/{symbol.upper()}"
        resp = requests.get(url, headers=self.cfg.auth_headers(), timeout=15)
        if resp.status_code == 404:
            return None
        resp.raise_for_status()
        return resp.json()

    # -----------------------------
    # Trading actions
    # -----------------------------
    def buy_shares(self, symbol: str, qty: float, order_type="market", tif="day", limit_price=None):
        """Buy shares of a symbol via Alpaca."""
        url = f"{self.cfg.base_url}/v2/orders"
        payload = {
            "symbol": symbol.upper(),
            "qty": str(qty),
            "side": "buy",
            "type": order_type,
            "time_in_force": tif,
        }
        if order_type == "limit" and limit_price:
            payload["limit_price"] = str(limit_price)

        resp = requests.post(url, headers=self.cfg.auth_headers(), json=payload, timeout=15)
        resp.raise_for_status()
        return resp.json()

    def sell_shares(self, symbol: str, qty: float, order_type="market", tif="day", limit_price=None):
        """Sell shares of a symbol via Alpaca."""
        url = f"{self.cfg.base_url}/v2/orders"
        payload = {
            "symbol": symbol.upper(),
            "qty": str(qty),
            "side": "sell",
            "type": order_type,
            "time_in_force": tif,
        }
        if order_type == "limit" and limit_price:
            payload["limit_price"] = str(limit_price)

        resp = requests.post(url, headers=self.cfg.auth_headers(), json=payload, timeout=15)
        resp.raise_for_status()
        return resp.json()

    def close_all_positions(self):
        """Flatten portfolio (sell all positions)."""
        url = f"{self.cfg.base_url}/v2/positions"
        resp = requests.delete(url, headers=self.cfg.auth_headers(), timeout=15)
        resp.raise_for_status()
        return resp.json()

    # -----------------------------
    # Reporting
    # -----------------------------
    def report(self):
        """Return a summary of account, cash, buying power, positions."""
        acct = self.get_account()
        positions = self.get_positions()
        summary = {
            "timestamp": datetime.utcnow().isoformat(),
            "cash": acct["cash"],
            "buying_power": acct["buying_power"],
            "portfolio_value": acct["portfolio_value"],
            "positions": [
                {
                    "symbol": p["symbol"],
                    "qty": p["qty"],
                    "market_value": p["market_value"],
                    "unrealized_pl": p["unrealized_pl"],
                }
                for p in positions
            ],
        }
        return summary

    def get_orders(self, status: str = "all", limit: int = 25):
        """Fetch recent Alpaca orders.
        
        Args:
            status: Filter orders by status ("open", "closed", "all")
            limit: Maximum number of orders to return
        """
        url = f"{self.cfg.base_url}/v2/orders"
        params = {"status": status, "limit": limit, "direction": "desc"}
        resp = requests.get(url, headers=self.cfg.auth_headers(), params=params, timeout=15)
        resp.raise_for_status()
        return resp.json()
