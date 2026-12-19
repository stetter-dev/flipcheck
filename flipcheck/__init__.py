from .engine import analyze, DealReport
from .parser import parse
from .fx import rate as fx_rate

__all__ = ["analyze", "DealReport", "parse", "fx_rate"]


def check(text: str) -> str:
    """One-shot: free text in, rendered verdict out."""
    kw = parse(text)
    if kw["buy_price"] is None or kw["sell_price"] is None:
        return (
            "Tell me the deal like: 'Nike Dunk buy 699 sell 899 on dewu' "
            "or 'buy $80 sell $140 ebay shipping 12'. "
            "I'll deduct platform fees and tell you BUY or PASS."
        )
    fx, source = fx_rate(kw["buy_currency"], kw["sell_currency"])
    try:
        report = analyze(fx_rate=fx, **kw)
    except ValueError as e:
        return f"⚠️ {e}"
    return report.render() + f"\n(FX source: {source}; fees are estimates — verify before buying.)"
