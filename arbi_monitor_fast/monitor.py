
# -*- coding: utf-8 -*-
"""
WLD Worldchain DEX ↔ Gate Futures монитор спреда
- Интервал: 3 сек (config.INTERVAL_SEC)
- Порог: 4% (config.THRESHOLD_PCT)
- Кулдаун: 180 сек (config.TIMEOUT_SEC)
- Алерты в TG, если заполнены TG_BOT_TOKEN и TG_CHAT_ID в config.py
"""
import argparse
import logging
import math
import time
from datetime import datetime, timezone

import config
from datasources.dexscreener_worldchain import get_worldchain_price_usd
from datasources.gate_futures import get_gate_futures_last
from notifier.telegram import send_message


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def percent_spread(a: float, b: float) -> float:
    mid = (a + b) / 2.0
    if mid <= 0:
        return 0.0
    return abs(a - b) / mid * 100.0


def format_money(x: float) -> str:
    if x >= 1:
        return f"${x:,.6f}".rstrip("0").rstrip(".")
    return f"${x:.8f}".rstrip("0").rstrip(".")


def build_message(price_dex: float, price_gate: float, delta_pct: float) -> str:
    # ссылки "в тексте" через HTML <a>
    return (
        f"🔥 спред ≥ {config.THRESHOLD_PCT:.2f}%  ({delta_pct:.2f}%)\n\n"
        f"WLD Worldchain DEX → Gate Futures\n"
        f"Цена DEX: {format_money(price_dex)}\n"
        f"Цена Gate Futures: {format_money(price_gate)}\n\n"
        f"🔗 Ссылки:\n"
        f"• <a href=\"{config.DEX_LINK}\">WLD на Worldchain DEX</a>\n"
        f"• <a href=\"{config.GATE_LINK}\">WLD на Gate Futures</a>\n\n"
        f"🕒 {utc_now()}"
    )


def main():
    parser = argparse.ArgumentParser(description="Монитор спреда WLD Worldchain DEX ↔ Gate Futures")
    parser.add_argument("--interval", type=float, default=config.INTERVAL_SEC, help="интервал опроса, сек")
    parser.add_argument("--threshold", type=float, default=config.THRESHOLD_PCT, help="порог спреда, %")
    parser.add_argument("--timeout", type=float, default=config.TIMEOUT_SEC, help="кулдаун после алерта, сек")
    parser.add_argument("--once", action="store_true", help="один цикл и выход")
    parser.add_argument("--force-alert", action="store_true", help="тестовый ALERT (без проверки порога, но с кулдауном)")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

    last_alert_ts = 0.0

    logging.info("Старт мониторинга: WLD — Worldchain DEX vs Gate Futures")
    logging.info(f"Порог: {args.threshold:.2f}% | Интервал: {args.interval:.0f}s | Таймаут: {int(args.timeout)}s")
    logging.info(f"DEX link: {config.DEX_LINK}")
    logging.info(f"Gate link: {config.GATE_LINK}")

    def cycle_once() -> bool:
        nonlocal last_alert_ts
        dex = get_worldchain_price_usd(config.DEX_URL)
        gate = get_gate_futures_last(config.GATE_TICKER_URL)

        if dex is None or gate is None:
            logging.warning(f"Не удалось получить цену: DEX={dex} Gate={gate}")
            return False

        delta = percent_spread(dex, gate)
        logging.info(f"DEX={dex:.8f} | Gate={gate:.8f} | Δ={delta:.2f}%")

        now = time.time()
        can_alert = (now - last_alert_ts) >= args.timeout

        if args.force_alert and can_alert:
            text = build_message(dex, gate, delta)
            print("\n=== ALERT (force) ===\n" + text + "\n=====================\n")
            # telegram
            if config.TG_BOT_TOKEN and config.TG_CHAT_ID:
                ok = send_message(config.TG_BOT_TOKEN, config.TG_CHAT_ID, text, parse_mode=config.TG_PARSE_MODE)
                logging.info(f"TG sent: {ok}")
            last_alert_ts = now
            return True

        if delta >= args.threshold and can_alert:
            text = build_message(dex, gate, delta)
            print("\n=== ALERT ===\n" + text + "\n=============\n")
            # telegram
            if config.TG_BOT_TOKEN and config.TG_CHAT_ID:
                ok = send_message(config.TG_BOT_TOKEN, config.TG_CHAT_ID, text, parse_mode=config.TG_PARSE_MODE)
                logging.info(f"TG sent: {ok}")
            last_alert_ts = now
            return True

        return False

    if args.once:
        cycle_once()
        return

    while True:
        cycle_once()
        time.sleep(max(0.1, args.interval))


if __name__ == "__main__":
    main()
