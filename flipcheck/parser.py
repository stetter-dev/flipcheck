"""Parse a free-text deal description into analyze() kwargs.

Examples:
  "Nike Dunk Low buy 699 sell 899 on dewu"
  "buy $80 sell $140 ebay shipping 12"
  "李宁 飞电 buy ¥450 sell ¥620 dewu"
"""
import re

CURRENCY_HINTS = {"¥": "CNY", "￥": "CNY", "$": "USD", "€": "EUR", "£": "GBP"}
PLATFORMS = ["dewu", "ebay", "stockx"]
BRANDS = ["nike", "adidas", "li-ning", "lining", "camel", "李宁", "骆驼"]


def _num(text: str, keywords: list[str]) -> float | None:
    for kw in keywords:
        m = re.search(kw + r"\s*[:=]?\s*[¥￥$€£]?\s*(-?[\d,]+(?:\.\d+)?)", text, re.I)
        if m:
            return float(m.group(1).replace(",", ""))
    return None


def parse(text: str) -> dict:
    low = text.lower()
    buy = _num(text, [r"buy(?:ing)?(?:\s*price)?", r"cost", r"进价", r"买入"])
    sell = _num(text, [r"sell(?:ing)?(?:\s*price)?", r"list(?:ing)?", r"售价", r"卖出"])
    shipping = _num(text, [r"shipping", r"运费"]) or 0.0
    if buy is None or sell is None:
        nums = [float(n.replace(",", "")) for n in re.findall(r"[\d,]+(?:\.\d+)?", text)]
        if buy is None and len(nums) >= 1:
            buy = nums[0]
        if sell is None and len(nums) >= 2:
            sell = nums[1]
    platform = next((p for p in PLATFORMS if p in low), "dewu")
    brand = next((b for b in BRANDS if b in low or b in text), None)
    ccy = next((c for sym, c in CURRENCY_HINTS.items() if sym in text), None)
    if ccy is None:
        ccy = "CNY" if platform == "dewu" else "USD"
    # Product name: text before the first keyword/number, trimmed.
    product = re.split(r"\bbuy\b|\bcost\b|\d", text, flags=re.I)[0].strip(" ,，:：-")
    return {
        "product": product, "platform": platform, "brand": brand,
        "buy_price": buy, "sell_price": sell, "shipping": shipping,
        "buy_currency": ccy, "sell_currency": ccy,
    }
