"""
config.py - load env variables and defaults
"""
import os

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")  # e.g. 8233...
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")      # e.g. 6023...
LUNARCRUSH_KEY = os.getenv("LUNARCRUSH_KEY")          # djfiyf...
NEWS_API_KEY = os.getenv("NEWS_API_KEY")              # 1xRp...

# Detection thresholds (tune these)
PRICE_CHANGE_THRESHOLD = float(os.getenv("PRICE_CHANGE_THRESHOLD", "15"))   # percent over 24h
QUOTE_VOLUME_MIN = float(os.getenv("QUOTE_VOLUME_MIN", "100000"))          # USDT minimum quote volume
GALAXY_SCORE_THRESHOLD = float(os.getenv("GALAXY_SCORE_THRESHOLD", "70"))
SOCIAL_VOL_THRESHOLD = float(os.getenv("SOCIAL_VOL_THRESHOLD", "1000"))

# runtime
SLEEP_SECONDS = int(os.getenv("SLEEP_SECONDS", "300"))   # 300s = 5min
ALERT_COOLDOWN_SECONDS = int(os.getenv("ALERT_COOLDOWN_SECONDS", "1800"))  # 30 min cooldown per symbol

# files
LIST_FILE = os.getenv("LIST_FILE", "listed_coins.txt")