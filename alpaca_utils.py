# alpaca_utils.py
import os
from dataclasses import dataclass
from typing import Dict

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass


@dataclass
class AlpacaConfig:
    key_id: str
    secret_key: str
    base_url: str = "https://paper-api.alpaca.markets"
    data_url: str = "https://data.alpaca.markets"

    @classmethod
    def from_env(cls) -> "AlpacaConfig":
        key = os.getenv("ALPACA_API_KEY_ID", "").strip()
        sec = os.getenv("ALPACA_API_SECRET_KEY", "").strip()
        base = os.getenv("ALPACA_BASE_URL", "https://paper-api.alpaca.markets").rstrip("/")
        data = os.getenv("ALPACA_DATA_URL", "https://data.alpaca.markets").rstrip("/")
        if not key or not sec:
            raise SystemExit("Missing ALPACA_API_KEY_ID / ALPACA_API_SECRET_KEY. "
                             "Set them in environment or .env.")
        return cls(key, sec, base, data)

    def auth_headers(self) -> Dict[str, str]:
        return {
            "APCA-API-KEY-ID": self.key_id,
            "APCA-API-SECRET-KEY": self.secret_key,
            "Content-Type": "application/json",
        }
