#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني أصول الريل التجريبي (صور + لوجو مؤقت + أصوات) للعرض فقط.

ده مش جزء من المصنع — المصنع نفسه (make_reel.py) مش محتاج غير ffmpeg.
السكربت ده محتاج Pillow وgTTS عشان يولّد الصور والصوت التجريبي:

    pip install pillow gtts
    python factory/examples/build_demo_assets.py
"""
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

W, H = 1080, 1920
LAVENDER = [(214, 205, 240), (196, 184, 232), (170, 156, 214), (146, 130, 196)]

LINES = [
    "ده ريل تجريبي من مصنع الريلز",
    "الصور بتتبدل مع الصوت أوتوماتيك",
    "والترجمة العربية محروقة في الفيديو",
    "واللوجو ثابت فوق الشمال",
]


def gradient(top, bottom):
    img = Image.new("RGB", (W, H), top)
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    return img


def make_image(idx, colour):
    img = gradient(colour, tuple(max(0, c - 45) for c in colour))
    d = ImageDraw.Draw(img, "RGBA")
    # دايرة ناعمة في النص كعنصر بصري بسيط (بديل مؤقت لتصميم حقيقي)
    r = 330
    d.ellipse([W // 2 - r, H // 2 - r - 120, W // 2 + r, H // 2 + r - 120],
              fill=(255, 255, 255, 60))
    d.ellipse([W // 2 - 40, H // 2 - 160, W // 2 + 40, H // 2 - 80],
              fill=(255, 255, 255, 150))
    # شريط سفلي بسيط
    d.rectangle([0, H - 470, W, H], fill=(60, 40, 100, 60))
    path = ASSETS / f"{idx}.png"
    img.save(path)
    return path


def make_logo():
    size = 260
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([2, 2, size - 2, size - 2], fill=(255, 255, 255, 255),
              outline=(107, 74, 158, 255), width=10)
    d.ellipse([40, 40, size - 40, size - 40], fill=(107, 74, 158, 255))
    try:
        font = ImageFont.truetype(
            str(HERE.parent / "fonts" / "NotoSansArabic-Bold.ttf"), 96)
    except Exception:
        font = ImageFont.load_default()
    txt = "و"
    box = d.textbbox((0, 0), txt, font=font)
    d.text(((size - (box[2] - box[0])) / 2 - box[0],
            (size - (box[3] - box[1])) / 2 - box[1]), txt, font=font,
           fill=(255, 255, 255, 255))
    path = ASSETS / "logo.png"
    img.save(path)
    return path


def make_audio():
    from gtts import gTTS
    paths = []
    for i, line in enumerate(LINES, start=1):
        raw = ASSETS / f"line{i}.raw.mp3"
        gTTS(line, lang="ar").save(str(raw))
        wav = ASSETS / f"line{i}.mp3"
        # قص السكوت من الأول والآخر عشان الريل يبقى قصير ومركّز
        trim = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,"
                "areverse,silenceremove=start_periods=1:start_threshold=-45dB:"
                "start_silence=0.05,areverse")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw),
                        "-af", trim + ",atempo=1.3", "-ar", "48000", "-ac", "1",
                        "-b:a", "96k", str(wav)], check=True)
        raw.unlink()
        paths.append(wav)
    return paths


def main():
    images = [make_image(i, c) for i, c in enumerate(LAVENDER, start=1)]
    logo = make_logo()
    audio = make_audio()
    print("images:", [p.name for p in images])
    print("logo:", logo.name)
    print("audio:", [p.name for p in audio])


if __name__ == "__main__":
    main()
