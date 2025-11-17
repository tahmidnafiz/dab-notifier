import os
import time
import requests
from bs4 import BeautifulSoup

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_USER_ID = os.getenv("TELEGRAM_USER_ID")

URL = "https://www.dabbolig.dk/find-bolig/?clearParams=true"

CHECK_INTERVAL = 10  # seconds

seen_listings = set()

def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": TELEGRAM_USER_ID, "text": msg})

def fetch_listings():
    r = requests.get(URL, timeout=10)
    soup = BeautifulSoup(r.text, "html.parser")
    items = soup.select(".property-tile")
    listings = []
    for item in items:
        title = item.get_text(strip=True)
        link = item.get("href") or ""
        full_link = "https://www.dabbolig.dk" + link if link.startswith("/") else link
        listings.append((title, full_link))
    return listings

def main():
    send_telegram("🔍 Bot started. Monitoring 24/7 every 10 seconds.")
    global seen_listings
    while True:
        try:
            listings = fetch_listings()
            for title, link in listings:
                if link not in seen_listings:
                    seen_listings.add(link)
                    send_telegram(f"🏠 NEW LISTING:\n{title}\n{link}")
        except Exception as e:
            send_telegram(f"⚠️ Error: {e}")
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()
