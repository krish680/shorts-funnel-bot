import asyncio
import os
import textwrap
from io import BytesIO
import edge_tts
import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from moviepy.editor import AudioFileClip, ImageClip, CompositeVideoClip

WIDTH, HEIGHT = 1080, 1920


def load_font(size: int, bold: bool = True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf" if bold else "C:\\Windows\\Fonts\\arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


async def _generate_tts_async(text: str, output_mp3: str, voice: str):
    communicate = edge_tts.Communicate(text, voice, rate="+10%")
    await communicate.save(output_mp3)


def build_script(deal: dict, handle: str) -> str:
    discount = deal.get("discount", 70)
    price = deal.get("deal_price")
    mrp = deal.get("mrp")
    short_title = " ".join(deal["title"].split()[:10])

    if price and mrp and mrp > price:
        price_line = f"Originally {mrp} rupees, now dropped to just {price} rupees!"
    elif price:
        price_line = f"Grab it right now for just {price} rupees!"
    else:
        price_line = f"Massive {discount} percent price drop happening right now!"

    return (
        f"Stop scrolling! Huge {discount} percent loot deal alert! "
        f"{short_title}. {price_line} "
        f"Stock runs out in minutes. Join our Telegram channel {handle} or check the pinned link to grab it before the price goes back up!"
    )


def create_vertical_poster(deal: dict, output_png: str, handle: str) -> str:
    # Download product image
    resp = requests.get(deal["image_url"], timeout=15)
    resp.raise_for_status()
    prod_img = Image.open(BytesIO(resp.content)).convert("RGB")

    # Create dark blurred gradient background (1080x1920)
    bg = prod_img.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(35))
    overlay = Image.new("RGBA", (WIDTH, HEIGHT), (12, 14, 22, 215))
    canvas = Image.alpha_composite(bg.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(canvas)

    # Top Red Urgency Banner
    draw.rounded_rectangle([(80, 110), (WIDTH - 80, 235)], radius=28, fill=(225, 29, 72))
    font_banner = load_font(54, bold=True)
    banner_text = f"🚨 {deal.get('discount', 70)}% OFF LOOT ALERT 🚨"
    bbox = draw.textbbox((0, 0), banner_text, font=font_banner)
    tw = bbox[2] - bbox[0]
    draw.text(((WIDTH - tw) // 2, 142), banner_text, font=font_banner, fill=(255, 255, 255))

    # Center White Product Card
    card_top, card_bottom = 300, 1060
    draw.rounded_rectangle([(90, card_top), (WIDTH - 90, card_bottom)], radius=40, fill=(255, 255, 255))

    # Fit product image cleanly inside card
    max_w, max_h = 820, 680
    prod_img.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    px = (WIDTH - prod_img.width) // 2
    py = card_top + (760 - prod_img.height) // 2
    canvas.paste(prod_img, (px, py))

    # Product Title
    font_title = load_font(48, bold=True)
    wrapped_title = textwrap.fill(deal["title"][:85], width=32)
    draw.multiline_text((100, 1110), wrapped_title, font=font_title, fill=(248, 250, 252), spacing=14)

    # Price Tag Box
    price = deal.get("deal_price")
    mrp = deal.get("mrp")
    font_price = load_font(68, bold=True)
    font_mrp = load_font(44, bold=False)

    if price:
        price_str = f"DEAL: ₹{price:,}"
        draw.text((100, 1340), price_str, font=font_price, fill=(74, 222, 128))
        if mrp and mrp > price:
            mrp_str = f"MRP: ₹{mrp:,}"
            draw.text((100, 1430), mrp_str, font=font_mrp, fill=(148, 163, 184))
    else:
        draw.text((100, 1350), f"SAVE {deal.get('discount', 70)}% TODAY!", font=font_price, fill=(74, 222, 128))

    # Bottom Telegram CTA Box
    draw.rounded_rectangle([(80, 1550), (WIDTH - 80, 1760)], radius=32, fill=(37, 99, 235))
    font_cta1 = load_font(44, bold=True)
    font_cta2 = load_font(54, bold=True)
    draw.text((130, 1580), "🔗 LINK IN PINNED COMMENT & BIO", font=font_cta1, fill=(224, 242, 254))
    draw.text((130, 1655), f"Telegram: {handle}", font=font_cta2, fill=(255, 255, 255))

    canvas.save(output_png, quality=95)
    return output_png


def render_deal_short(deal: dict, work_dir: str = "output") -> str:
    os.makedirs(work_dir, exist_ok=True)
    handle = os.getenv("TELEGRAM_CHANNEL_HANDLE", "@kkmegaloot").strip()
    voice = os.getenv("TTS_VOICE", "en-IN-PrabhatNeural").strip()

    deal_id = deal["deal_id"]
    audio_path = os.path.join(work_dir, f"{deal_id}.mp3")
    poster_path = os.path.join(work_dir, f"{deal_id}.png")
    video_path = os.path.join(work_dir, f"short_{deal_id}.mp4")

    script = build_script(deal, handle)
    asyncio.run(_generate_tts_async(script, audio_path, voice))
    create_vertical_poster(deal, poster_path, handle)

    audio_clip = AudioFileClip(audio_path)
    duration = audio_clip.duration + 0.6

    # Subtle dynamic zoom-in motion so YouTube recognizes active motion
    img_clip = (
        ImageClip(poster_path)
        .set_duration(duration)
        .resize(lambda t: 1.0 + 0.04 * (t / duration))
        .set_position("center")
    )

    final_video = CompositeVideoClip([img_clip], size=(WIDTH, HEIGHT)).set_audio(audio_clip)
    final_video.write_videofile(
        video_path,
        fps=24,
        codec="libx264",
        audio_codec="aac",
        preset="veryfast",
        logger=None,
    )

    audio_clip.close()
    final_video.close()
    return video_path
