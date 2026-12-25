from dataclasses import dataclass

from schema.base import RejectionReason


@dataclass(frozen=True)
class StockCase:
    name: str
    initial: int | None
    quantity: int
    remaining: int | None
    reason: RejectionReason | None = None


RESERVED = StockCase("reserved", initial=10, quantity=3, remaining=7)

STOCK_CASES = (
    RESERVED,
    StockCase("last-item", initial=1, quantity=1, remaining=0),
    StockCase(
        "insufficient-stock",
        initial=2,
        quantity=4,
        remaining=2,
        reason=RejectionReason.INSUFFICIENT_STOCK,
    ),
    StockCase(
        "unknown-sku", initial=None, quantity=1, remaining=None, reason=RejectionReason.UNKNOWN_SKU
    ),
)
