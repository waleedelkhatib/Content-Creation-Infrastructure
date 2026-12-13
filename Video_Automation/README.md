# Video_Automation — الفيديو

تجميع الصوت والصور في فيديو نهائي، بترجمة، من غير أي برنامج مونتاج مدفوع.

## الأدوات

- **FFmpeg** (LGPL-2.1+ / GPL-2.0+) — https://github.com/FFmpeg/FFmpeg — الدمج، الضغط، استخراج الصوت، إضافة الترجمة.
- **MoviePy** (MIT) — https://github.com/Zulko/moviepy — مونتاج برمجي ببايثون.
- **pyVideoTrans** (GPL-3.0) — https://github.com/jianchang512/pyvideotrans — ترجمة ودمج دبلجة.
- **yt-dlp** (Unlicense) — https://github.com/yt-dlp/yt-dlp — تنزيل مواد مرجعية.

## أوامر أساسية

```bash
# صور + صوت = فيديو
ffmpeg -loop 1 -i cover.png -i voice.wav -shortest -c:v libx264 -pix_fmt yuv420p out.mp4

# دمج ملف ترجمة srt
ffmpeg -i out.mp4 -vf "subtitles=subs.srt" -c:a copy out_subbed.mp4

# ضغط مناسب لليوتيوب
ffmpeg -i out.mp4 -c:v libx264 -crf 20 -preset slow -c:a aac -b:a 192k final.mp4
```

## ترتيب الإنتاج

1. سكريبت نهائي (`Scripts/`)
2. تعليق صوتي (`Audio/`)
3. صور/مشاهد (`Visuals/`)
4. تجميع + ترجمة (الفولدر ده)
5. مراجعة بصرية للفيديو النهائي قبل النشر
