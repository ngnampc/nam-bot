import os
import requests
from dotenv import load_dotenv
from datetime import datetime, timezone
import time

# Load biến môi trường từ .env
load_dotenv()

# Lấy biến môi trường
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
LUNARCRUSH_KEY = os.getenv("LUNARCRUSH_KEY")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

# Các cấu hình tùy chọn
PRICE_CHANGE_THRESHOLD = int(os.getenv("PRICE_CHANGE_THRESHOLD", 15))
QUOTE_VOLUME_MIN = int(os.getenv("QUOTE_VOLUME_MIN", 100000))
GALAXY_SCORE_THRESHOLD = int(os.getenv("GALAXY_SCORE_THRESHOLD", 70))
SOCIAL_VOL_THRESHOLD = int(os.getenv("SOCIAL_VOL_THRESHOLD", 1000))
SLEEP_SECONDS = int(os.getenv("SLEEP_SECONDS", 300))
ALERT_COOLDOWN_SECONDS = int(os.getenv("ALERT_COOLDOWN_SECONDS", 1800))
LIST_FILE = os.getenv("LIST_FILE", "listed_coins.txt")

# Hàm lấy thời gian hiện tại chuẩn UTC
def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

# Hàm gửi tin nhắn Telegram
def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }
    try:
        resp = requests.post(url, data=data)
        resp.raise_for_status()
        print(f"[{now()}] Telegram message sent.")
    except Exception as e:
        print(f"[{now()}] Telegram send error: {e}")

# Hàm gọi LunarCrush API
def get_lunarcrush_data(symbol):
    url = f"https://lunarcrush.com/api3/assets?symbol={symbol}&limit=1&key={LUNARCRUSH_KEY}"
    try:
        resp = requests.get(url)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError as e:
        print(f"[{now()}] lunarcrush error for {symbol}: {e}")
        return None
    except Exception as e:
        print(f"[{now()}] lunarcrush unknown error for {symbol}: {e}")
        return None

# Hàm gọi NewsAPI
def get_newsapi_data(query):
    url = "https://newsapi.org/v2/everything"
    params = {
        "q": query,
        "pageSize": 1,
        "sortBy": "publishedAt",
        "language": "en",
        "apiKey": NEWS_API_KEY
    }
    try:
        resp = requests.get(url, params=params)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError as e:
        print(f"[{now()}] newsapi error for {query}: {e}")
        return None
    except Exception as e:
        print(f"[{now()}] newsapi unknown error for {query}: {e}")
        return None

# Hàm đọc danh sách coin từ file
def load_coin_list():
    if not os.path.isfile(LIST_FILE):
        print(f"[{now()}] List file {LIST_FILE} not found, using default list")
        return ["PERL", "TROY", "VITE", "DREP", "WTC", "PNT"]
    with open(LIST_FILE, "r") as f:
        coins = [line.strip().upper() for line in f if line.strip()]
    return coins

# Main loop
def main():
    send_telegram(f"🤖 Pump watcher started at {now()}")

    coins = load_coin_list()
    print(f"[{now()}] Loaded {len(coins)} coins: {coins}")

    last_alert_time = {}

    while True:
        for coin in coins:
            lc_data = get_lunarcrush_data(coin)
            if lc_data and "data" in lc_data and lc_data["data"]:
                asset = lc_data["data"][0]
                price_change = asset.get("percent_change_24h")
                quote_volume = asset.get("quote_volume_24h")
                galaxy_score = asset.get("galaxy_score")
                social_volume = asset.get("social_volume_24h")

                print(f"[{now()}] {coin} - Price change: {price_change}, Volume: {quote_volume}, Galaxy: {galaxy_score}, Social vol: {social_volume}")

                # Kiểm tra điều kiện alert
                if (price_change is not None and abs(price_change) >= PRICE_CHANGE_THRESHOLD and
                    quote_volume is not None and quote_volume >= QUOTE_VOLUME_MIN and
                    galaxy_score is not None and galaxy_score >= GALAXY_SCORE_THRESHOLD and
                    social_volume is not None and social_volume >= SOCIAL_VOL_THRESHOLD):

                    # Kiểm tra cooldown alert
                    last_time = last_alert_time.get(coin, 0)
                    now_ts = time.time()
                    if now_ts - last_time > ALERT_COOLDOWN_SECONDS:
                        message = (
                            f"🚨 <b>{coin}</b> Pump Alert!\n"
                            f"Price Change 24h: {price_change:.2f}%\n"
                            f"Volume 24h: {quote_volume}\n"
                            f"Galaxy Score: {galaxy_score}\n"
                            f"Social Volume 24h: {social_volume}\n"
                            f"Check details on LunarCrush."
                        )
                        send_telegram(message)
                        last_alert_time[coin] = now_ts
                    else:
                        print(f"[{now()}] Alert cooldown active for {coin}, skipping alert.")
                else:
                    print(f"[{now()}] Conditions not met for {coin}")

            else:
                print(f"[{now()}] No data from LunarCrush for {coin}")

            # Lấy tin tức mới nhất
            news_data = get_newsapi_data(f"{coin} OR {coin} coin OR {coin} crypto")
            if news_data and news_data.get("articles"):
                article = news_data["articles"][0]
                title = article.get("title", "No title")
                url = article.get("url", "")
                published_at = article.get("publishedAt", "")

                print(f"[{now()}] News for {coin}: {title} ({published_at})")
            else:
                print(f"[{now()}] No news data for {coin}")

        print(f"[{now()}] Sleeping for {SLEEP_SECONDS} seconds...\n")
        time.sleep(SLEEP_SECONDS)

if __name__ == "__main__":
    main()
