import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from flipcheck import analyze, parse, check
from flipcheck.fees import dewu


def test_dewu_base_formula():
    # net ≈ price*0.94 - 48 (tech fee inside clamp range)
    assert abs(dewu(1000).net - (1000 * 0.94 - 48)) < 0.01


def test_dewu_brand_surcharge():
    assert dewu(1000, "li-ning").net < dewu(1000).net
    assert abs(dewu(1000, "camel").net - (1000 * 0.83 - 48)) < 0.01


def test_profitable_deal_buys():
    r = analyze(product="Nike Dunk", buy_price=699, sell_price=999, platform="dewu")
    assert r.profit > 0 and r.verdict.startswith("BUY")
    assert r.breakeven_sell < 999
    assert r.max_buy_price > 699  # could pay more and still hit 15% ROI


def test_thin_deal_passes():
    # Headline spread +¥50, but fees eat it: the classic trap.
    r = analyze(buy_price=850, sell_price=900, platform="dewu")
    assert r.verdict.startswith("PASS")


def test_parser():
    kw = parse("Nike Dunk Low buy 699 sell 899 on dewu")
    assert kw["buy_price"] == 699 and kw["sell_price"] == 899
    assert kw["platform"] == "dewu" and "Nike" in kw["product"]


def test_check_renders():
    out = check("buy $80 sell $140 ebay shipping 12")
    assert "Verdict:" in out and "Profit:" in out



def test_rejects_nonpositive_prices():
    for kw in ({"buy_price": -100, "sell_price": 1000},
               {"buy_price": 0, "sell_price": 1000},
               {"buy_price": 500, "sell_price": 0},
               {"buy_price": 500, "sell_price": -1000}):
        try:
            analyze(**kw)
        except ValueError:
            continue
        raise AssertionError(f"expected ValueError for {kw}")
    assert "greater than 0" in check("buy -100 sell 1000 on dewu")


def test_render_states_buy_rule():
    out = analyze(buy_price=500, sell_price=1000, platform="dewu").render()
    assert "BUY rule: profit at least 30 CNY and ROI at least 8%" in out
    assert "15% is only the target ROI" in out


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn(); print("ok", name)
