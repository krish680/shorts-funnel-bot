import hashlib
import re
import feedparser
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}

DEAL_FEEDS = [
    "https://www.desidime.com/deals.rss",
    "https://www.freekaamaal.com/feed",
]


def extract_discount_percent(text: str) -> int:
    matches = re.findall(r'(\d{1,2})\s*%\s*(?:off|discount)?', text, re.IGNORECASE)
    if matches:
        return max(int(m) for m in matches)
    return 0


def extract_prices(text: str):
    prices = re.findall(r'(?:₹|Rs\.?\s*)([\d,]+)', text, re.IGNORECASE)
    numeric = []
    for p in prices:
        try:
            val = int(p.replace(",", ""))
            if val > 0:
                numeric.append(val)
        except ValueError:
            pass
    if len(numeric) >= 2:
        return min(numeric), max(numeric)
    elif len(numeric) == 1:
        return numeric[0], None
    return None, None


def extract_og_image(post_url: str) -> str:
    try:
        resp = requests.get(post_url, headers=HEADERS, timeout=12)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, "html.parser")
            og_img = soup.find("meta", property="og:image")
            if og_img and og_img.get("content"):
                return og_img["content"].strip()
    except Exception as e:
        print(f"[Image Fetch Warning] {post_url}: {e}")
    return ""


def fetch_top_video_deals(min_discount: int = 55) -> list[dict]:
    deals = []
    for feed_url in DEAL_FEEDS:
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries[:20]:
                title = entry.get("title", "").strip()
                link = entry.get("link", "").strip()
                summary = entry.get("summary", "")

                combined = f"{title} {summary}"
                discount = extract_discount_percent(combined)
                deal_price, mrp = extract_prices(combined)

                if discount == 0 and deal_price and mrp and mrp > deal_price:
                    discount = round(((mrp - deal_price) / mrp) * 100)

                if discount >= min_discount or "loot" in title.lower():
                    image_url = extract_og_image(link)
                    if not image_url:
                        continue
                    deal_id = hashlib.sha256(title.lower().encode("utf-8")).hexdigest()[:16]
                    deals.append({
                        "deal_id": deal_id,
                        "title": title,
                        "image_url": image_url,
                        "discount": discount if discount > 0 else 70,
                        "deal_price": deal_price,
                        "mrp": mrp,
                    })
        except Exception as e:
            print(f"[Feed Error] {feed_url}: {e}")

    # Sort highest discount first
    deals.sort(key=lambda d: d["discount"], reverse=True)
    return deals
