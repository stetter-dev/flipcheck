"""FlipCheck verdict engine.

The job: a reseller is about to spend real money on inventory.
FlipCheck is hired to answer one question before they pay:
"After platform fees, shipping and FX, do I actually make money —
and what is the most I can pay for this to still be worth it?"
"""
from dataclasses import dataclass, field

from .fees import compute


@dataclass
class DealReport:
    product: str
    platform: str
    buy_price: float        # in buy currency
    buy_currency: str
    sell_price: float       # in sell currency
    sell_currency: str
    fx_rate: float          # sell_currency per 1 buy_currency
    shipping: float         # in sell currency, extra cost to fulfil
    net_received: float     # sell currency, after platform fees
    fee_lines: dict
    cost_in_sell_ccy: float
    profit: float           # sell currency
    roi: float              # profit / cost
    margin: float           # profit / sell price
    breakeven_sell: float   # sell price where profit = 0 (approx)
    max_buy_price: float    # buy currency, for target ROI
    verdict: str            # BUY / MARGINAL / PASS
    reasons: list = field(default_factory=list)
    min_profit: float = 30.0
    target_roi: float = 0.15

    def render(self) -> str:
        lines = [
            f"🔍 FlipCheck: {self.product or 'unnamed product'} on {self.platform}",
            f"Buy {self.buy_price:,.2f} {self.buy_currency} "
            f"(= {self.cost_in_sell_ccy:,.2f} {self.sell_currency} @ FX {self.fx_rate:.4f})"
            f" → Sell {self.sell_price:,.2f} {self.sell_currency}",
            "Platform deductions:",
        ]
        for name, amount in self.fee_lines.items():
            lines.append(f"  - {name}: -{amount:,.2f} {self.sell_currency}")
        if self.shipping:
            lines.append(f"  - fulfilment shipping: -{self.shipping:,.2f} {self.sell_currency}")
        lines += [
            f"You actually receive: {self.net_received - self.shipping:,.2f} {self.sell_currency}",
            f"Profit: {self.profit:+,.2f} {self.sell_currency} "
            f"(ROI {self.roi:+.1%}, margin {self.margin:+.1%})",
            f"Break-even sale price: ~{self.breakeven_sell:,.2f} {self.sell_currency}",
            f"Max buy price for {self.target_roi:.0%} ROI: {self.max_buy_price:,.2f} {self.buy_currency}",
            f"BUY rule: profit at least {self.min_profit:,.0f} {self.sell_currency} "
            f"and ROI at least 8%; {self.target_roi:.0%} is only the target ROI "
            "behind the max buy price, not the BUY threshold.",
            f"Verdict: {self.verdict}",
        ]
        lines += [f"  • {r}" for r in self.reasons]
        return "\n".join(lines)


def analyze(
    *,
    product: str = "",
    platform: str = "dewu",
    brand: str | None = None,
    buy_price: float,
    buy_currency: str = "CNY",
    sell_price: float,
    sell_currency: str = "CNY",
    fx_rate: float = 1.0,
    shipping: float = 0.0,
    min_profit: float = 30.0,
    target_roi: float = 0.15,
) -> DealReport:
    # Reject nonsense inputs at the edge (peer feedback, v2): a negative
    # buy price used to sail through and produce absurd profit/ROI.
    if buy_price is None or buy_price <= 0:
        raise ValueError("Buy price must be greater than 0 — check the price you entered.")
    if sell_price is None or sell_price <= 0:
        raise ValueError("Sell price must be greater than 0 — check the price you entered.")
    if fx_rate <= 0:
        raise ValueError("FX rate must be greater than 0.")
    if shipping < 0:
        raise ValueError("Shipping cannot be negative.")
    fees = compute(platform, sell_price, brand)
    cost_sell = buy_price * fx_rate
    profit = fees.net - shipping - cost_sell
    roi = profit / cost_sell if cost_sell else 0.0
    margin = profit / sell_price if sell_price else 0.0

    # Break-even: binary-search the sale price where profit crosses 0,
    # because fee models have clamps (e.g. Dewu tech fee ¥15-249).
    lo, hi = 0.0, max(sell_price * 3, cost_sell * 3, 1.0)
    for _ in range(60):
        mid = (lo + hi) / 2
        if compute(platform, mid, brand).net - shipping - cost_sell < 0:
            lo = mid
        else:
            hi = mid
    breakeven = (lo + hi) / 2

    # Most you can pay (buy ccy) and still hit target ROI.
    max_cost_sell = (fees.net - shipping) / (1 + target_roi)
    max_buy = max_cost_sell / fx_rate if fx_rate else 0.0

    reasons = []
    if profit < 0:
        verdict = "PASS ❌"
        reasons.append("You lose money after fees — the headline spread is an illusion.")
    elif profit < min_profit:
        verdict = "PASS ❌"
        reasons.append(
            f"Profit under {min_profit:.0f} {sell_currency}: one return or price dip wipes it out."
        )
    elif roi < 0.08:
        verdict = "MARGINAL ⚠️"
        reasons.append("Positive but thin ROI for inventory risk; negotiate the buy price down.")
    else:
        verdict = "BUY ✅"
        reasons.append("Healthy spread after all platform deductions.")
    if sell_price and breakeven > sell_price * 0.9 and profit > 0:
        reasons.append("Break-even is close to your sale price — little room for a price cut.")

    return DealReport(
        product=product, platform=platform,
        buy_price=buy_price, buy_currency=buy_currency,
        sell_price=sell_price, sell_currency=sell_currency,
        fx_rate=fx_rate, shipping=shipping,
        net_received=fees.net, fee_lines=fees.fees,
        cost_in_sell_ccy=cost_sell, profit=profit, roi=roi, margin=margin,
        breakeven_sell=breakeven, max_buy_price=max_buy,
        verdict=verdict, reasons=reasons,
    )
