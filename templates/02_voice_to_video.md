# قالب ٢: صوت + صور → فيديو نهائي

**المدخلات**: `voice_final.wav`، فولدر `images/`، اختياري `subs.srt`.
**المخرجات**: `final.mp4` (1080×1920 للريلز أو 1920×1080 لليوتيوب).

## الخطوات

1. جهّز الصور بنفس المقاس قبل أي حاجة:

```bash
mkdir -p images_resized
for f in images/*.jpg; do
  ffmpeg -i "$f" -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2" "images_resized/$(basename "$f")"
done
```

2. حوّل الصور لمقاطع بمدة محسوبة (مثال: ٤ صور، كل واحدة ٥ ثواني):

```bash
ffmpeg -framerate 1/5 -pattern_type glob -i 'images_resized/*.jpg' \
  -c:v libx264 -pix_fmt yuv420p -vf fps=30 slides.mp4
```

3. ادمج الصوت مع الصورة:

```bash
ffmpeg -i slides.mp4 -i voice_final.wav -shortest -c:v copy -c:a aac -b:a 192k video.mp4
```

4. أضف الترجمة:

```bash
ffmpeg -i video.mp4 -vf "subtitles=subs.srt:force_style='FontSize=18'" -c:a copy video_subbed.mp4
```

5. تصدير نهائي مناسب للنشر:

```bash
ffmpeg -i video_subbed.mp4 -c:v libx264 -crf 20 -preset slow -c:a aac -b:a 192k final.mp4
```

## التشيك ليست

- [ ] اتفرجت على الفيديو كامل من أوله لآخره
- [ ] الصوت والفيديو متزامنين
- [ ] الترجمة مقروءة ومش مغطية وش حد
- [ ] المقاس والـbitrate مناسبين للمنصة
