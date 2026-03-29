
# -*- coding: utf-8 -*-

# === Monitor timing/thresholds ===
INTERVAL_SEC = 3          # опрос каждые N секунд
THRESHOLD_PCT = 4.0       # порог спреда в процентах
TIMEOUT_SEC = 180         # кулдаун после алерта (сек)

# === Sources (URLs & links for message) ===
# DexScreener: WLD pool на Worldchain
DEX_URL  = "https://api.dexscreener.com/latest/dex/pairs/worldchain/0x610e319b3a3ab56a0ed5562927d37c233774ba39"
DEX_LINK = "https://dexscreener.com/worldchain/0x610e319b3a3ab56a0ed5562927d37c233774ba39"

# Gate Futures: WLD_USDT тикер
GATE_TICKER_URL = "https://api.gateio.ws/api/v4/futures/usdt/tickers?contract=WLD_USDT"
GATE_LINK       = "https://www.gate.com/ru/futures/USDT/WLD_USDT"

# === Telegram ===
# Укажите токен и чат, чтобы включить TG-алерты
TG_BOT_TOKEN = ""            # например: "1234567890:AA..."
TG_CHAT_ID   = ""            # например: "-1002633102501"
TG_PARSE_MODE = "HTML"       # HTML безопаснее для ссылок

# Логика: если TG_BOT_TOKEN и TG_CHAT_ID непустые, алерты уходят в Telegram
