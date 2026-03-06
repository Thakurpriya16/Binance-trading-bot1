#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet trading bot.

Usage examples:
  # Market BUY
  python cli.py place --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit SELL
  python cli.py place --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 100000

  # Stop-Market BUY (bonus order type)
  python cli.py place --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 95000

  # Check account balance
  python cli.py account
"""

from __future__ import annotations

import argparse
import sys

from bot.client import BinanceClient, BinanceAPIError
from bot.logging_config import setup_logger
from bot.orders import OrderRequest, OrderResult, place_order
from bot.validators import ValidationError

logger = setup_logger("trading_bot.cli")


# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------

def _print_separator(char: str = "─", width: int = 60) -> None:
    print(char * width)


def _print_order_summary(request: OrderRequest) -> None:
    _print_separator()
    print("  ORDER SUMMARY")
    _print_separator()
    print(f"  Symbol     : {request.symbol}")
    print(f"  Side       : {request.side}")
    print(f"  Type       : {request.order_type}")
    print(f"  Quantity   : {request.quantity}")
    if request.price:
        print(f"  Price      : {request.price}")
    if request.stop_price:
        print(f"  Stop Price : {request.stop_price}")
    _print_separator()


def _print_order_result(result: OrderResult) -> None:
    if result.success:
        print("\n  ✅  ORDER PLACED SUCCESSFULLY")
        _print_separator()
        print(f"  Order ID     : {result.order_id}")
        print(f"  Status       : {result.status}")
        print(f"  Executed Qty : {result.executed_qty}")
        if result.avg_price:
            print(f"  Avg Price    : {result.avg_price}")
        _print_separator()
    else:
        print("\n  ❌  ORDER FAILED")
        _print_separator()
        print(f"  Reason : {result.error}")
        _print_separator()


# ---------------------------------------------------------------------------
# Sub-command handlers
# ---------------------------------------------------------------------------

def cmd_place(args: argparse.Namespace, client: BinanceClient) -> int:
    """Handle the 'place' sub-command."""
    try:
        request = OrderRequest.from_raw(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
            stop_price=args.stop_price,
        )
    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print(f"\n  ⚠️  Validation Error: {exc}\n")
        return 1

    _print_order_summary(request)
    result = place_order(client, request)
    _print_order_result(result)
    return 0 if result.success else 1


def cmd_account(args: argparse.Namespace, client: BinanceClient) -> int:
    """Display account balance information."""
    try:
        account = client.get_account()
    except (BinanceAPIError, ConnectionError, TimeoutError) as exc:
        logger.error("Failed to fetch account info: %s", exc)
        print(f"\n  ❌  Error: {exc}\n")
        return 1

    assets = [a for a in account.get("assets", []) if float(a.get("walletBalance", 0)) > 0]
    _print_separator()
    print("  ACCOUNT BALANCES (non-zero)")
    _print_separator()
    if assets:
        for asset in assets:
            print(
                f"  {asset['asset']:<8} wallet={float(asset['walletBalance']):.4f}  "
                f"unrealizedPnl={float(asset.get('unrealizedProfit', 0)):.4f}"
            )
    else:
        print("  No funded assets found.")
    _print_separator()
    return 0


def cmd_ping(args: argparse.Namespace, client: BinanceClient) -> int:
    """Ping the Binance API."""
    try:
        client.ping()
        server_time = client.get_server_time()
        print(f"\n  ✅  Connected to Binance Futures Testnet  (server time: {server_time})\n")
        return 0
    except Exception as exc:
        logger.error("Ping failed: %s", exc)
        print(f"\n  ❌  Cannot reach API: {exc}\n")
        return 1


# ---------------------------------------------------------------------------
# Argument parser
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet – simplified trading bot",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # ── place ──────────────────────────────────────────────────────────
    place_parser = subparsers.add_parser("place", help="Place a new order")
    place_parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    place_parser.add_argument(
        "--side", required=True, choices=["BUY", "SELL"], help="Order side"
    )
    place_parser.add_argument(
        "--type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        help="Order type",
    )
    place_parser.add_argument("--quantity", required=True, type=float, help="Order quantity")
    place_parser.add_argument(
        "--price", type=float, default=None, help="Limit price (required for LIMIT)"
    )
    place_parser.add_argument(
        "--stop-price",
        dest="stop_price",
        type=float,
        default=None,
        help="Stop price (required for STOP_MARKET)",
    )

    # ── account ────────────────────────────────────────────────────────
    subparsers.add_parser("account", help="Show account balances")

    # ── ping ───────────────────────────────────────────────────────────
    subparsers.add_parser("ping", help="Test API connectivity")

    return parser


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    client = BinanceClient()

    dispatch = {
        "place": cmd_place,
        "account": cmd_account,
        "ping": cmd_ping,
    }

    handler = dispatch.get(args.command)
    if handler is None:
        parser.print_help()
        sys.exit(1)

    sys.exit(handler(args, client))


if __name__ == "__main__":
    main()
