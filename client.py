import os
import requests
from dotenv import load_dotenv
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from bot.logging_config import logger

class BinanceFuturesClient:
    """
    Singleton wrapper for API logic. Connects to Futures Testnet with automated string conversion protocols.
    """
    def __init__(self, dry_run: bool = False):
        load_dotenv()
        self.dry_run = dry_run
        
        api_key = os.getenv("BINANCE_API_KEY")
        api_secret = os.getenv("BINANCE_API_SECRET")
        
        if not api_key or not api_secret or api_key == "your_key_here":
            if not self.dry_run:
                logger.error("System Boot denied: Environment API keys missing or using placeholders.")
                raise ValueError("BINANCE_API_KEY and BINANCE_API_SECRET must be configured accurately in your .env file.")
            
        if self.dry_run and (not api_key or api_key == "your_key_here"):
            self.client = None
            logger.info("Service Mock Connected: Dry-Run Active without live API keys.")
        else:
            self.client = Client(api_key, api_secret, testnet=True)
            logger.info("Service Connected: Binance Futures (USDT-M) Testnet Initialized.")

    def _format_number(self, num: float) -> str:
        """Strips scientific e-notation and enforces precise string casting for Binance endpoints."""
        if num is None:
            return None
        formatted = f"{num:.8f}".rstrip('0').rstrip('.')
        return formatted if formatted else "0"

    def get_futures_balance(self) -> float:
        """
        Fetches the active available (withdrawable) USDT balance from your Futures testnet wallet.
        """
        logger.info("📡 Checking remote account balances...")
        try:
            balances = self.client.futures_account_balance()
            for asset in balances:
                if asset["asset"] == "USDT":
                    # withdrawAvailable acts as your free margin ready for immediate trading
                    return float(asset["withdrawAvailable"])
            return 0.0
        except Exception as e:
            logger.error(f"[X] Failed to fetch account balance: {e}")
            raise
            
    def get_market_price(self, symbol: str) -> float:
        """Helper to get current ticker price for approximate margin calculations on MARKET orders."""
        try:
            ticker = self.client.futures_symbol_ticker(symbol=symbol.upper())
            return float(ticker["price"])
        except Exception:
            return 0.0

    def place_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float = None, stop_price: float = None, dry_run: bool = False) -> dict:
        """
        Builds the payload and commits order conditionally.
        Supports --dry-run (Option C Bonus) for rapid mock testing without API margin penalty.
        """
        params = {
            "symbol": symbol.upper(),
            "side": side.upper(),
            "type": order_type.upper(),
            "quantity": self._format_number(quantity)
        }
        
        if order_type.upper() == "LIMIT":
            params["timeInForce"] = "GTC"
            params["price"] = self._format_number(price)
        elif order_type.upper() == "STOP":
            params["timeInForce"] = "GTC"
            params["price"] = self._format_number(price)
            params["stopPrice"] = self._format_number(stop_price)

        logger.info(f"[{'DRY-RUN' if dry_run else 'LIVE'}] Prepared Payload -> {params}")

        if dry_run:
            logger.info("DRY-RUN active. Circumventing remote network endpoints. Emitting fake success block.")
            return {
                "orderId": "SIMULATED-DRY-RUN",
                "status": "SIMULATED_NEW",
                "executedQty": self._format_number(quantity),
                "price": self._format_number(price) if price else "MARKET_EVAL",
            }

        try:
            response = self.client.futures_create_order(**params)
            logger.info(f"[LIVE] Transaction Executed -> Block ID: {response.get('orderId')}")
            return response
            
        except BinanceAPIException as e:
            logger.error(f"[X] Binance Rejected Request -> Code: {e.status_code} | Msg: {e.message}")
            raise 
        except (BinanceRequestException, requests.exceptions.RequestException) as e:
            logger.error(f"[X] Network Disconnected -> Error: {e}")
            raise
        except Exception as e:
            logger.error(f"[X] Fatal Exception -> Error: {e}")
            raise
