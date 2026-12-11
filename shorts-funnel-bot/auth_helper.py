"""
Run this script ONCE on your Windows PC to authorize your YouTube channel
and print your YOUTUBE_REFRESH_TOKEN for GitHub Secrets.

Prerequisites:
1. Go to https://console.cloud.google.com/ -> Create Project -> Enable 'YouTube Data API v3'.
2. Go to APIs & Services -> Credentials -> Create Credentials -> OAuth client ID -> Desktop app.
3. Download the JSON file and save it in this folder as 'client_secret.json'.
4. Run: python auth_helper.py
"""
import json
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def main():
    flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
    creds = flow.run_local_server(port=0)

    with open("client_secret.json", "r", encoding="utf-8") as f:
        client_data = json.load(f).get("installed", {})

    print("\n" + "=" * 60)
    print("COPY THESE 3 VALUES INTO YOUR GITHUB REPOSITORY SECRETS:")
    print("=" * 60)
    print(f"YOUTUBE_CLIENT_ID     : {client_data.get('client_id')}")
    print(f"YOUTUBE_CLIENT_SECRET : {client_data.get('client_secret')}")
    print(f"YOUTUBE_REFRESH_TOKEN : {creds.refresh_token}")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
