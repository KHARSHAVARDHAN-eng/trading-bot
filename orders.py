from bot.client import BinanceFuturesClient
from bot.validators import validate_order_inputs, ValidationError
from bot.logging_config import logger
from binance.exceptions import BinanceAPIException, BinanceRequestException
import requests
import time

def execute_order(symbol: str, side: str, order_type: str, quantity: float, price: float = None, stop_price: float = None, retries: int = 3, dry_run: bool = False):
    try:
        # Pre-flight strict logic checks
        validate_order_inputs(symbol, side, order_type, quantity, price, stop_price)
        
        client = BinanceFuturesClient(dry_run=dry_run)
        
        # Structure payload to return early info for the CLI UI
        order_meta = {
            "available_balance": 0.0,
            "approx_required": 0.0
        }
        
        # Check Pre-Trade Account Margin
        if not dry_run:
            available_usdt = client.get_futures_balance()
            
            # Predict the value (use price arg if limit, else fetch live ticker for market)
            eval_price = price if price and price > 0 else client.get_market_price(symbol)
            notional_value = quantity * eval_price
            
            # Assuming a standard 10x testnet safety leverage boundary approximation
            approx_required = notional_value / 10.0
            
            order_meta["available_balance"] = available_usdt
            order_meta["approx_required"] = approx_required
            
            if available_usdt < approx_required:
                msg = f"Insufficient balance to place this order."
                return _format_error_response(msg, meta=order_meta)

        for attempt in range(1, retries + 1):
            try:
                response = client.place_order(symbol, side, order_type, quantity, price, stop_price, dry_run)
                return _format_success_response(response, dry_run, meta=order_meta)
                
            except BinanceAPIException as e:
                if e.status_code >= 500 and attempt < retries:
                    wait = attempt * 2
                    logger.warning(f"Binance Server 5xx [Attempt {attempt}]. Retrying packet in {wait}s...")
                    time.sleep(wait)
                    continue
                return _format_error_response(f"Refusal from Exchange [{e.status_code}]: {e.message}", meta=order_meta)
                
            except (BinanceRequestException, requests.exceptions.RequestException) as e:
                if attempt < retries:
                    wait = attempt * 2
                    logger.warning(f"Network Unstable [Attempt {attempt}]. Retrying packet in {wait}s...")
                    time.sleep(wait)
                    continue
                return _format_error_response(f"Connection Failed (Max Retries): {str(e)}", meta=order_meta)
                
            except Exception as e:
                return _format_error_response(f"System Critical Error: {str(e)}", meta=order_meta)
                
    except ValidationError as ve:
        return _format_error_response(f"Invalid Constraints: {str(ve)}")
    except ValueError as config_ve:
        return _format_error_response(f"Configuration Security: {str(config_ve)}")
    except Exception as general_error:
        return _format_error_response(f"Core System Exception: {str(general_error)}")


def _format_success_response(api_resp: dict, dry_run: bool, meta: dict = None) -> dict:
    return {
        "success": True,
        "message": "Transaction safely simulated." if dry_run else "Order successfully deployed to nodes.",
        "meta": meta or {},
        "data": {
            "orderId": api_resp.get("orderId"),
            "status": api_resp.get("status", "NEW"),
            "executedQty": api_resp.get("executedQty", api_resp.get("origQty", api_resp.get("quantity"))),
            "avgPrice": api_resp.get("avgPrice") or api_resp.get("price")
        }
    }

def _format_error_response(error_msg: str, meta: dict = None) -> dict:
    return {
        "success": False,
        "message": error_msg,
        "meta": meta or {},
        "data": None
    }
