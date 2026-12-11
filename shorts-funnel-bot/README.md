# 24/7 Automated Faceless Shorts Funnel Engine (Project #2)

Automatically turns top 55%+ discount deals into vertical 1080x1920 videos with neural Indian-English voiceovers (`edge-tts`) and publishes them 4x daily to **YouTube Shorts** on GitHub Actions to drive free traffic to `@kkmegaloot`.

## Setup Guide (5 Minutes)

### Step 1: Get Your One-Time YouTube Refresh Token (On Your PC)
1. Open [Google Cloud Console](https://console.cloud.google.com/), create a project, and enable **YouTube Data API v3**.
2. Go to **APIs & Services -> OAuth consent screen** (choose External -> add your Gmail as a Test User).
3. Go to **Credentials -> Create Credentials -> OAuth client ID -> Desktop app** and download the JSON file as `client_secret.json` inside this folder.
4. Open PowerShell in this folder and run:
   ```powershell
   pip install google-auth-oauthlib
   python auth_helper.py
   ```
5. Log in with the Google account that owns your YouTube Shorts channel and copy the 3 printed values (`YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`, `YOUTUBE_REFRESH_TOKEN`).

### Step 2: Push to GitHub & Add Secrets
1. Create a new GitHub repository (e.g., `shorts-funnel-bot`) and push the **contents** of this folder directly to the root of the repo.
2. Enable **Read and write permissions** under **Settings -> Actions -> General -> Workflow permissions**.
3. Under **Settings -> Secrets and variables -> Actions**, add:
   - `TELEGRAM_CHANNEL_HANDLE` -> `@kkmegaloot`
   - `TELEGRAM_CHANNEL_URL` -> `https://t.me/kkmegaloot`
   - `YOUTUBE_CLIENT_ID`
   - `YOUTUBE_CLIENT_SECRET`
   - `YOUTUBE_REFRESH_TOKEN`
4. Go to **Actions -> 24/7 Automated YouTube Shorts Funnel -> Run workflow**!
