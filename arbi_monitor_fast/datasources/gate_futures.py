
# -*- coding: utf-8 -*-
import requests
from typing import Optional

def get_gate_futures_last(url: str, timeout: float = 10.0) -> Optional[float]:
    """
    Gate futures (USDT perp) — забираем последнюю цену ('last').
    """
    r = requests.get(url, timeout=timeout, headers={"User-Agent": "arbi-monitor/1.0"})
    r.raise_for_status()
    arr = r.json()
    if isinstance(arr, list) and arr:
        it = arr[0]
        try:
            return float(it.get("last"))
        except Exception:
            return None
    return None
