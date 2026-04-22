import argparse
import sys
from bot.orders import execute_order
from dotenv import load_dotenv

def main():
    load_dotenv()

    parser = argparse.ArgumentParser(
        description="🚀 High-Performance Binance Futures Trading Client",
        epilog="Examples:\n"
               "  python main.py --symbol ADAUSDT --side BUY --type MARKET --quantity 100\n"
               "  python main.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.05 --price 68500\n"
               "  python main.py --symbol ETHUSDT --side SELL --type STOP --quantity 0.5 --price 3400 --stop-price 3450 --dry-run\n",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument("--symbol", type=str, required=True, help="Pair code mapping (e.g., BTCUSDT)")
    parser.add_argument("--side", type=str, required=True, choices=["BUY", "SELL", "buy", "sell"], help="Action: BUY or SELL")
    parser.add_argument("--type", type=str, required=True, choices=["MARKET", "LIMIT", "STOP", "market", "limit", "stop"], help="Mechanism: MARKET, LIMIT, STOP")
    parser.add_argument("--quantity", type=float, required=True, help="Float-scale trading size amount")
    
    parser.add_argument("--price", type=float, help="Rate target cap (Required natively for LIMIT and STOP)")
    parser.add_argument("--stop-price", type=float, help="Trigger condition rate (Required natively for STOP)")
    
    parser.add_argument("--retries", type=int, default=3, help="Exponential network retry ceiling bounds")
    parser.add_argument("--dry-run", action="store_true", help="Simulate entire order pipeline without committing margin")
    
    args = parser.parse_args()
    
    print("\n\033[1;36m" + "═" * 50 + "\033[0m")
    print(f"\033[1m{'🛠️  SYSTEM REQUEST DISPATCH':^50}\033[0m")
    print("\033[1;36m" + "═" * 50 + "\033[0m")
    
    if args.dry_run:
        print("\033[1;33m" + f"{'⚠️  NOTICE: DRY RUN MODE IS ACTIVE  ⚠️':^50}\033[0m")
        print("\033[1;36m" + "═" * 50 + "\033[0m")

    print(f"  \033[1mSymbol\033[0m         :  {args.symbol.upper()}")
    print(f"  \033[1mSide\033[0m           :  \033[1;32m{args.side.upper()}\033[0m" if args.side.lower() == 'buy' else f"  \033[1mSide\033[0m           :  \033[1;31m{args.side.upper()}\033[0m")
    print(f"  \033[1mType\033[0m           :  {args.type.upper()}")
    print(f"  \033[1mQuantity\033[0m       :  {args.quantity}")
    if args.price is not None:
        print(f"  \033[1mReq. Price\033[0m     :  {args.price}")
    if args.stop_price is not None:
        print(f"  \033[1mTrigger Rate\033[0m   :  {args.stop_price}")
    
    print("\033[1;36m" + "═" * 50 + "\033[0m")
    print("🔄 Compiling packet and transacting. Standby...\n")
    
    result = execute_order(
        symbol=args.symbol,
        side=args.side,
        order_type=args.type,
        quantity=args.quantity,
        price=args.price,
        stop_price=args.stop_price,
        retries=args.retries,
        dry_run=args.dry_run
    )
    
    print("\033[1;36m" + "═" * 50 + "\033[0m")
    print(f"\033[1m{'📊 TERMINAL RESPONSE STATUS':^50}\033[0m")
    print("\033[1;36m" + "═" * 50 + "\033[0m")
    
    # Pre-Trade Execution Metrics Evaluation (if LIVE mode)
    meta = result.get("meta", {})
    if not args.dry_run and meta:
        avail_bal = meta.get("available_balance", 0.0)
        approx_req = meta.get("approx_required", 0.0)
        
        print("\033[1m  [ Financial Diagnostics ]\033[0m")
        print(f"  Current Balance :  \033[1;33m{avail_bal:.2f} USDT\033[0m")
        print(f"  Est. Required   :  \033[1;35m{approx_req:.2f} USDT\033[0m")
        print("\033[1;36m" + "─" * 50 + "\033[0m")

    # Pass / Fail Responses
    if result.get("success"):
        print("  \033[1;32m[ ✓ ] STATUS CODE   :  SUCCESS\033[0m")
        data = result.get("data", {})
        print(f"  \033[1m• Platform ID\033[0m     :  {data.get('orderId')}")
        print(f"  \033[1m• Network State\033[0m   :  {data.get('status')}")
        print(f"  \033[1m• Final Quantity\033[0m  :  {data.get('executedQty')}")
        print(f"  \033[1m• Averaged Price\033[0m  :  {data.get('avgPrice')}")
    else:
        print("  \033[1;31m[ ✗ ] STATUS CODE   :  REJECTED / FAILED\033[0m")
        print(f"  \033[1m• Incident Log\033[0m    :  {result.get('message')}")
    print("\033[1;36m" + "═" * 50 + "\033[0m\n")

if __name__ == "__main__":
    main()
