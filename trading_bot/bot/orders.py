"""High-level order placement logic, decoupled from the CLI."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .client import BinanceClient, BinanceAPIError
from .logging_config import setup_logger
from .validators import (
    ValidationError,
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_stop_price,
    validate_symbol,
)

logger = setup_logger("trading_bot.orders")


@dataclass
class OrderRequest:
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: float | None = None
    stop_price: float | None = None
    time_in_force: str = "GTC"
    reduce_only: bool = False

    @classmethod
    def from_raw(
        cls,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str | float,
        price: str | float | None = None,
        stop_price: str | float | None = None,
        time_in_force: str = "GTC",
        reduce_only: bool = False,
    ) -> "OrderRequest":
        """Validate raw user input and return a typed OrderRequest."""
        sym = validate_symbol(symbol)
        sd = validate_side(side)
        ot = validate_order_type(order_type)
        qty = validate_quantity(quantity)
        pr = validate_price(price, ot)
        sp = validate_stop_price(stop_price, ot)
        return cls(
            symbol=sym,
            side=sd,
            order_type=ot,
            quantity=qty,
            price=pr,
            stop_price=sp,
            time_in_force=time_in_force,
            reduce_only=reduce_only,
        )


@dataclass
class OrderResult:
    success: bool
    order_id: int | None = None
    status: str | None = None
    executed_qty: float | None = None
    avg_price: float | None = None
    raw: dict | None = None
    error: str | None = None


def place_order(client: BinanceClient, request: OrderRequest) -> OrderResult:
    """Execute the order and return a structured result."""
    try:
        response: dict[str, Any] = client.place_order(
            symbol=request.symbol,
            side=request.side,
            order_type=request.order_type,
            quantity=request.quantity,
            price=request.price,
            stop_price=request.stop_price,
            time_in_force=request.time_in_force,
            reduce_only=request.reduce_only,
        )
        return OrderResult(
            success=True,
            order_id=response.get("orderId"),
            status=response.get("status"),
            executed_qty=float(response.get("executedQty", 0)),
            avg_price=float(response.get("avgPrice", 0)) or None,
            raw=response,
        )
    except (BinanceAPIError, ConnectionError, TimeoutError) as exc:
        logger.error("Order failed: %s", exc)
        return OrderResult(success=False, error=str(exc), raw={})
    except Exception as exc:
        logger.exception("Unexpected error during order placement: %s", exc)
        return OrderResult(success=False, error=f"Unexpected error: {exc}", raw={})
