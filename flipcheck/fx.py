"""Live FX via frankfurter.app (free, no key), with offline fallback."""
import json
import urllib.request

FALLBACK = {  # units per 1 USD, rough Dec-2026 levels
    "USD": 1.0, "CNY": 7.1, "EUR": 0.92, "GBP": 0.79,
    "JPY": 155.0, "KRW": 1380.0, "HKD": 7.8,
}


def rate(from_ccy: str, to_ccy: str) -> tuple[float, str]:
    """Return (to_ccy per 1 from_ccy, source)."""
    from_ccy, to_ccy = from_ccy.upper(), to_ccy.upper()
    if from_ccy == to_ccy:
        return 1.0, "same currency"
    try:
        url = f"https://api.frankfurter.app/latest?from={from_ccy}&to={to_ccy}"
        with urllib.request.urlopen(url, timeout=5) as resp:
            data = json.loads(resp.read())
        return float(data["rates"][to_ccy]), f"live FX {data.get('date', '')}"
    except Exception:
        if from_ccy in FALLBACK and to_ccy in FALLBACK:
            return FALLBACK[to_ccy] / FALLBACK[from_ccy], "offline fallback FX (approx.)"
        return 1.0, "FX unavailable, assumed 1.0 — check manually"
