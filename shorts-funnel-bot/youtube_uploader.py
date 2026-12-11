import os
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload


def upload_to_youtube_shorts(video_path: str, deal: dict) -> str:
    client_id = os.getenv("YOUTUBE_CLIENT_ID", "").strip()
    client_secret = os.getenv("YOUTUBE_CLIENT_SECRET", "").strip()
    refresh_token = os.getenv("YOUTUBE_REFRESH_TOKEN", "").strip()
    handle = os.getenv("TELEGRAM_CHANNEL_HANDLE", "@kkmegaloot").strip()
    tg_url = os.getenv("TELEGRAM_CHANNEL_URL", "https://t.me/kkmegaloot").strip()

    if not (client_id and client_secret and refresh_token):
        raise ValueError("Missing YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, or YOUTUBE_REFRESH_TOKEN.")

    creds = Credentials(
        token=None,
        refresh_token=refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    creds.refresh(Request())

    youtube = build("youtube", "v3", credentials=creds)

    discount = deal.get("discount", 70)
    clean_title = deal["title"][:65]
    yt_title = f"🚨 {discount}% OFF Loot! {clean_title} #Shorts"[:100]

    description = (
        f"🔥 {deal['title']}\n\n"
        f"👉 Grab this loot deal & daily 70%-90% price drops on our Telegram Channel:\n"
        f"🔗 {tg_url} (Search {handle} on Telegram)\n\n"
        f"#Shorts #LootDeals #AmazonDeals #FlipkartDeals #PriceDrop #IndiaDeals #ShoppingHacks"
    )

    body = {
        "snippet": {
            "title": yt_title,
            "description": description,
            "tags": ["Shorts", "Loot Deals", "Amazon Deals", "Flipkart Deals", "Price Drop", "Deals India"],
            "categoryId": "22",  # People & Blogs
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        _, response = request.next_chunk()

    video_id = response.get("id", "")
    print(f"🎬 Uploaded YouTube Short! Video ID: {video_id} -> https://youtube.com/shorts/{video_id}")
    return video_id
