

import os

import json

import hashlib

import requests

from bs4 import BeautifulSoup

from urllib.parse import urljoin, urlparse

BASE = "https://www.chromehearts.com/"

STATE_FILE = "seen_products.json"

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]

CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

session = requests.Session()

session.headers.update({

    "User-Agent": "Mozilla/5.0 ChromeHeartsDropMonitor/1.0"

})

def send_telegram(message):

    response = session.post(

        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",

        json={

            "chat_id": CHAT_ID,

            "text": message,

            "disable_web_page_preview": False

        },

        timeout=20

    )

    response.raise_for_status()

def get_product_links():

    response = session.get(BASE, timeout=30)

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    links = {}

    for a in soup.find_all("a", href=True):

        url = urljoin(BASE, a["href"]).split("#")[0]

        parsed = urlparse(url)

        if parsed.netloc not in ("www.chromehearts.com", "chromehearts.com"):

            continue

        path = parsed.path.lower()

        if any(word in path for word in (

            "product", "shop", "scents", "baccarat",

            "underwear", "socks", "intimates", "boxers"

        )):

            name = a.get_text(" ", strip=True)

            if name and len(name) > 1:

                links[url] = name

    return links

def main():

    current = get_product_links()

    if not current:

        raise RuntimeError("No product links found. Check website response.")

    if os.path.exists(STATE_FILE):

        with open(STATE_FILE, "r") as f:

            previous = json.load(f)

    else:

        previous = None

    if previous is None:

        with open(STATE_FILE, "w") as f:

            json.dump(current, f, indent=2)

        send_telegram(

            "Chrome Hearts Drops monitor is connected!\n"

            "Initial website scan completed. New links will be reported."

        )

        return

    new_items = {

        url: name for url, name in current.items()

        if url not in previous

    }

    for url, name in new_items.items():

        send_telegram(

            f"NEW CHROME HEARTS PAGE\n\n"

            f"{name}\n{url}\n\n"

            f"Official website"

        )

    with open(STATE_FILE, "w") as f:

        json.dump(current, f, indent=2)

    print(f"Checked {len(current)} links; {len(new_items)} new.")

if __name__ == "__main__":

    main()
