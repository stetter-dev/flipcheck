"""Platform fee models for resale marketplaces.

Fee schedules are estimates compiled from seller documentation and
first-hand merchant experience (Dec 2026). They are deliberately
transparent: every model exposes its components so a user can see
exactly where the money goes. Always verify against the platform's
current seller terms before committing capital.
"""
from dataclasses import dataclass


@dataclass
class FeeBreakdown:
    platform: str
    gross: float          # sale price, in sale currency
    fees: dict            # name -> amount deducted
    net: float            # what the seller actually receives

    @property
    def total_fees(self) -> float:
        return sum(self.fees.values())


def dewu(sale_price: float, brand: str | None = None) -> FeeBreakdown:
    """Dewu (得物) ordinary listing, CNY.

    Base: tech service fee 5% (min ¥15, max ¥249), operation fee
    ¥38/order, transfer fee 1%, consumer shipping subsidy ~¥10/order.
    Brand surcharges stack on top of the standard ~6%:
    Li-Ning totals ~8%, CAMEL totals ~11%.
    Net ≈ price*0.94 - 48 (base), price*0.86 - 48 (Li-Ning),
    price*0.83 - 48 (CAMEL).
    """
    brand_key = (brand or "").strip().lower()
    if brand_key in {"li-ning", "lining", "李宁"}:
        rate, label = 0.14, "brand+platform fees (Li-Ning ~14%)"
        fees = {label: sale_price * rate, "operation+shipping": 48.0}
    elif brand_key in {"camel", "骆驼"}:
        rate, label = 0.17, "brand+platform fees (CAMEL ~17%)"
        fees = {label: sale_price * rate, "operation+shipping": 48.0}
    else:
        tech = min(max(sale_price * 0.05, 15.0), 249.0)
        fees = {
            "tech service fee 5% (¥15-249)": tech,
            "operation fee": 38.0,
            "transfer fee 1%": sale_price * 0.01,
            "shipping subsidy (est.)": 10.0,
        }
    return FeeBreakdown("dewu", sale_price, fees, sale_price - sum(fees.values()))


def ebay(sale_price: float, brand: str | None = None) -> FeeBreakdown:
    """eBay estimate: ~13.25% final value fee + $0.30/order (USD)."""
    fees = {"final value fee ~13.25%": sale_price * 0.1325, "per-order fee": 0.30}
    return FeeBreakdown("ebay", sale_price, fees, sale_price - sum(fees.values()))


def stockx(sale_price: float, brand: str | None = None) -> FeeBreakdown:
    """StockX estimate: ~9% transaction + ~3% payment processing (USD)."""
    fees = {
        "transaction fee ~9%": sale_price * 0.09,
        "payment processing ~3%": sale_price * 0.03,
    }
    return FeeBreakdown("stockx", sale_price, fees, sale_price - sum(fees.values()))


def generic(sale_price: float, rate: float = 0.10, fixed: float = 0.0) -> FeeBreakdown:
    fees = {f"platform fee {rate:.0%}": sale_price * rate, "fixed fee": fixed}
    return FeeBreakdown("generic", sale_price, fees, sale_price - sum(fees.values()))


PLATFORMS = {"dewu": dewu, "ebay": ebay, "stockx": stockx}


def compute(platform: str, sale_price: float, brand: str | None = None) -> FeeBreakdown:
    fn = PLATFORMS.get(platform.strip().lower())
    if fn is None:
        return generic(sale_price)
    return fn(sale_price, brand)
