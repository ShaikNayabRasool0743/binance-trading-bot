"""
Order placement logic.
Builds the correct parameter payload for each order type and delegates
the actual HTTP call to BinanceClient.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from bot.client import BinanceClient

logger = logging.getLogger("trading_bot.orders")


# ── Result dataclass ─────────────────────────────────────────────────────────

@dataclass
class OrderResult:
    """Structured representation of a placed order's result."""

    success: bool
    order_id: int | None = None
    symbol: str = ""
    side: str = ""
    order_type: str = ""
    status: str = ""
    executed_qty: str = ""
    avg_price: str = ""
    raw_response: dict = field(default_factory=dict)
    error_message: str = ""

    def display(self) -> None:
        """Pretty-print the order result to stdout."""
        separator = "─" * 52
        if self.success:
            print(f"\n{'✅  ORDER PLACED SUCCESSFULLY':^52}")
            print(separator)
            print(f"  Order ID      : {self.order_id}")
            print(f"  Symbol        : {self.symbol}")
            print(f"  Side          : {self.side}")
            print(f"  Type          : {self.order_type}")
            print(f"  Status        : {self.status}")
            print(f"  Executed Qty  : {self.executed_qty}")
            print(f"  Avg Price     : {self.avg_price or 'N/A'}")
            print(separator)
        else:
            print(f"\n{'❌  ORDER FAILED':^52}")
            print(separator)
            print(f"  Reason : {self.error_message}")
            print(separator)


# ── Order placement functions ────────────────────────────────────────────────

def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
) -> OrderResult:
    """
    Place a MARKET order.

    Args:
        client:   Authenticated BinanceClient instance.
        symbol:   Trading pair (e.g. 'BTCUSDT').
        side:     'BUY' or 'SELL'.
        quantity: Order quantity.

    Returns:
        OrderResult with the API response details.
    """
    logger.info(
        "Preparing MARKET order | symbol=%s side=%s qty=%s",
        symbol, side, quantity,
    )

    params: dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": quantity,
    }

    print(f"\n📋  Order Request Summary")
    print(f"   Symbol   : {symbol}")
    print(f"   Side     : {side}")
    print(f"   Type     : MARKET")
    print(f"   Quantity : {quantity}")

    try:
        response = client.place_order(**params)
        return _build_result(response)
    except Exception as exc:
        logger.error("MARKET order failed: %s", exc)
        return OrderResult(success=False, error_message=str(exc))


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    time_in_force: str = "GTC",
) -> OrderResult:
    """
    Place a LIMIT order.

    Args:
        client:         Authenticated BinanceClient instance.
        symbol:         Trading pair (e.g. 'BTCUSDT').
        side:           'BUY' or 'SELL'.
        quantity:       Order quantity.
        price:          Limit price.
        time_in_force:  'GTC' (default), 'IOC', or 'FOK'.

    Returns:
        OrderResult with the API response details.
    """
    logger.info(
        "Preparing LIMIT order | symbol=%s side=%s qty=%s price=%s tif=%s",
        symbol, side, quantity, price, time_in_force,
    )

    params: dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": quantity,
        "price": price,
        "timeInForce": time_in_force,
    }

    print(f"\n📋  Order Request Summary")
    print(f"   Symbol        : {symbol}")
    print(f"   Side          : {side}")
    print(f"   Type          : LIMIT")
    print(f"   Quantity      : {quantity}")
    print(f"   Price         : {price}")
    print(f"   Time-In-Force : {time_in_force}")

    try:
        response = client.place_order(**params)
        return _build_result(response)
    except Exception as exc:
        logger.error("LIMIT order failed: %s", exc)
        return OrderResult(success=False, error_message=str(exc))


def place_stop_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    stop_price: float,
) -> OrderResult:
    """
    Place a STOP_MARKET (bonus) order.

    Args:
        client:     Authenticated BinanceClient instance.
        symbol:     Trading pair.
        side:       'BUY' or 'SELL'.
        quantity:   Order quantity.
        stop_price: Trigger price.

    Returns:
        OrderResult with the API response details.
    """
    logger.info(
        "Preparing STOP_MARKET order | symbol=%s side=%s qty=%s stop=%s",
        symbol, side, quantity, stop_price,
    )

    params: dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "type": "STOP_MARKET",
        "quantity": quantity,
        "stopPrice": stop_price,
    }

    print(f"\n📋  Order Request Summary")
    print(f"   Symbol     : {symbol}")
    print(f"   Side       : {side}")
    print(f"   Type       : STOP_MARKET")
    print(f"   Quantity   : {quantity}")
    print(f"   Stop Price : {stop_price}")

    try:
        response = client.place_order(**params)
        return _build_result(response)
    except Exception as exc:
        logger.error("STOP_MARKET order failed: %s", exc)
        return OrderResult(success=False, error_message=str(exc))


# ── Internal helpers ─────────────────────────────────────────────────────────

def _build_result(response: dict) -> OrderResult:
    """Convert a raw Binance order response into an OrderResult."""
    return OrderResult(
        success=True,
        order_id=response.get("orderId"),
        symbol=response.get("symbol", ""),
        side=response.get("side", ""),
        order_type=response.get("type", ""),
        status=response.get("status", ""),
        executed_qty=response.get("executedQty", "0"),
        avg_price=response.get("avgPrice", ""),
        raw_response=response,
    )
