
# -*- coding: utf-8 -*-
import requests
from typing import Optional

def get_worldchain_price_usd(url: str, timeout: float = 10.0) -> Optional[float]:
    """
    Возвращает цену в USD из DexScreener для указанного пула.
    Приоритет: priceUsd, затем fallback по priceNative*quoteToken.priceUsd.
    """
    r = requests.get(url, timeout=timeout, headers={"User-Agent": "arbi-monitor/1.0"})
    r.raise_for_status()
    data = r.json()

    pair = None
    if isinstance(data, dict) and "pairs" in data and data["pairs"]:
        pair = data["pairs"][0]
    elif isinstance(data, dict) and "pair" in data:
        pair = data["pair"]

    if not pair:
        return None

    def _f(x):
        try:
            return float(x)
        except Exception:
            return None

    price_usd = _f(pair.get("priceUsd"))
    if price_usd:
        return price_usd

    price_native = _f(pair.get("priceNative"))
    quote_price = _f((pair.get("quoteToken") or {}).get("priceUsd"))
    if price_native and quote_price:
        return price_native * quote_price
    return None
