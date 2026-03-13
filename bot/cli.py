"""
CLI entry point for the Binance Futures Testnet trading bot.

Usage examples:
  # Market BUY
  python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit SELL
  python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000

  # Stop-Market BUY (bonus)
  python -m bot.cli --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 60000

API credentials are read from environment variables:
  BINANCE_API_KEY
  BINANCE_API_SECRET
Or passed explicitly via --api-key / --api-secret flags.
"""

from __future__ import annotations

import argparse
import logging
import os
import sys

from bot.client import BinanceAPIError, BinanceClient
from bot.logging_config import setup_logging
from bot.orders import place_limit_order, place_market_order, place_stop_market_order
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading-bot",
        description="Binance Futures Testnet – simplified trading bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    # ── credentials ─────────────────────────────────────────────────────────
    creds = parser.add_argument_group("API credentials (can also be set via env vars)")
    creds.add_argument(
        "--api-key",
        default=os.getenv("BINANCE_API_KEY", ""),
        metavar="KEY",
        help="Binance Testnet API key (or set BINANCE_API_KEY env var)",
    )
    creds.add_argument(
        "--api-secret",
        default=os.getenv("BINANCE_API_SECRET", ""),
        metavar="SECRET",
        help="Binance Testnet API secret (or set BINANCE_API_SECRET env var)",
    )

    # ── order parameters ─────────────────────────────────────────────────────
    order = parser.add_argument_group("Order parameters")
    order.add_argument(
        "--symbol",
        required=True,
        help="Trading pair (e.g. BTCUSDT, ETHUSDT)",
    )
    order.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        type=str.upper,
        help="Order side: BUY or SELL",
    )
    order.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "STOP_MARKET"],
        type=str.upper,
        help="Order type: MARKET, LIMIT, or STOP_MARKET",
    )
    order.add_argument(
        "--quantity",
        required=True,
        help="Order quantity (e.g. 0.001 for BTC)",
    )
    order.add_argument(
        "--price",
        default=None,
        help="Limit price – required for LIMIT orders",
    )
    order.add_argument(
        "--stop-price",
        default=None,
        help="Stop trigger price – required for STOP_MARKET orders",
    )
    order.add_argument(
        "--tif",
        default="GTC",
        choices=["GTC", "IOC", "FOK"],
        help="Time-in-force for LIMIT orders (default: GTC)",
    )

    # ── misc ─────────────────────────────────────────────────────────────────
    parser.add_argument(
        "--log-dir",
        default="logs",
        help="Directory to write log files (default: logs/)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable DEBUG-level console output",
    )

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # ── logging ──────────────────────────────────────────────────────────────
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logger = setup_logging(log_dir=args.log_dir, level=log_level)

    # ── validate credentials ─────────────────────────────────────────────────
    if not args.api_key or not args.api_secret:
        logger.error(
            "API credentials missing. "
            "Set BINANCE_API_KEY / BINANCE_API_SECRET env vars or use --api-key / --api-secret."
        )
        sys.exit(1)

    # ── validate inputs ──────────────────────────────────────────────────────
    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
    except ValueError as exc:
        logger.error("Validation error: %s", exc)
        print(f"\n⚠️  Input Error: {exc}\n")
        sys.exit(1)

    # ── build client ─────────────────────────────────────────────────────────
    try:
        client = BinanceClient(api_key=args.api_key, api_secret=args.api_secret)
    except ValueError as exc:
        logger.error("Client init error: %s", exc)
        sys.exit(1)

    # ── place order ──────────────────────────────────────────────────────────
    try:
        if order_type == "MARKET":
            result = place_market_order(client, symbol, side, quantity)

        elif order_type == "LIMIT":
            result = place_limit_order(
                client, symbol, side, quantity, price, time_in_force=args.tif
            )

        elif order_type == "STOP_MARKET":
            result = place_stop_market_order(client, symbol, side, quantity, stop_price)

        else:
            logger.error("Unhandled order type: %s", order_type)
            sys.exit(1)

    except BinanceAPIError as exc:
        logger.error("Binance API error: code=%s msg=%s", exc.code, exc.message)
        print(f"\n❌  Binance API Error [{exc.code}]: {exc.message}\n")
        sys.exit(1)

    except Exception as exc:
        logger.exception("Unexpected error while placing order: %s", exc)
        print(f"\n❌  Unexpected Error: {exc}\n")
        sys.exit(1)

    # ── display result ───────────────────────────────────────────────────────
    result.display()

    if not result.success:
        sys.exit(1)


if __name__ == "__main__":
    main()
