import os
from dotenv import load_dotenv
from database import init_db, is_short_posted, mark_short_posted
from deal_fetcher import fetch_top_video_deals
from video_maker import render_deal_short
from youtube_uploader import upload_to_youtube_shorts

load_dotenv()


def run():
    print("🎥 Starting Automated Faceless Shorts Funnel Engine...")
    init_db()

    min_discount = int(os.getenv("MIN_DISCOUNT_PERCENT", "55"))
    max_shorts = int(os.getenv("MAX_SHORTS_PER_RUN", "1"))

    deals = fetch_top_video_deals(min_discount=min_discount)
    print(f"🔎 Found {len(deals)} high-discount deals with images.")

    uploaded = 0
    for deal in deals:
        if uploaded >= max_shorts:
            break
        if is_short_posted(deal["deal_id"]):
            continue

        print(f"🎨 Rendering Short for: {deal['title']}")
        video_path = render_deal_short(deal)

        video_id = upload_to_youtube_shorts(video_path, deal)
        mark_short_posted(deal["deal_id"], deal["title"], video_id)
        uploaded += 1

    print(f"🏁 Done! Shorts published this run: {uploaded}")


if __name__ == "__main__":
    run()
