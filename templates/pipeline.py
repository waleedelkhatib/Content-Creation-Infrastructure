#!/usr/bin/env python3
"""تشغيل سلسلة إنتاج المحتوى من ملف إعدادات واحد.

المراحل:
  1) tts      : script.txt  ->  voice.wav          (Piper)
  2) subs     : voice.wav   ->  voice.srt          (Whisper)
  3) video    : images/*    ->  final.mp4          (FFmpeg)

الاستخدام:
    python templates/pipeline.py projects/اسم-المشروع.json
    python templates/pipeline.py projects/اسم-المشروع.json --stage tts

ملاحظة: مفيش أي مفاتيح أو أسرار في الملف ده. أي إعداد سري يتقرأ من متغيرات البيئة.
"""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


def run(cmd, cwd):
    print("$", " ".join(cmd))
    result = subprocess.run(cmd, cwd=cwd)
    if result.returncode != 0:
        sys.exit(f"فشل الأمر (كود {result.returncode}): {' '.join(cmd)}")


def require(tool, hint):
    if shutil.which(tool) is None:
        sys.exit(f"مش لاقي أداة `{tool}`. {hint}")


def stage_tts(cfg, base):
    require("ffmpeg", "ثبّت FFmpeg وحطه على الـPATH.")
    script = base / cfg["script"]
    if not script.exists():
        sys.exit(f"ملف السكريبت مش موجود: {script}")
    out = base / cfg.get("voice_out", "voice.wav")
    text = script.read_text(encoding="utf-8")
    print(f"توليد الصوت من {script.name} ({len(text)} حرف) ...")
    # Piper: python -m piper --model <model> --output_file <out>
    with open(script, "rb") as f:
        subprocess.run(
            [sys.executable, "-m", "piper", "--model", cfg["voice_model"],
             "--output_file", str(out)],
            stdin=f, cwd=base, check=False,
        )
    if not out.exists():
        sys.exit("الصوت ماتولّدش. تأكد إن piper متثبت والموديل متحمّل.")
    # تنظيف وضبط المستوى
    clean = base / "voice_final.wav"
    run(["ffmpeg", "-y", "-i", str(out),
         "-af", "afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11",
         "-ar", "48000", str(clean)], base)
    return clean


def stage_subs(cfg, base, voice):
    require("whisper", "ثبّت whisper: pip install -U openai-whisper")
    run(["whisper", str(voice), "--model", "medium", "--language", "ar",
         "--output_format", "srt"], base)
    return base / (Path(voice).stem + ".srt")


def stage_video(cfg, base, voice, subs):
    require("ffmpeg", "ثبّت FFmpeg وحطه على الـPATH.")
    images = sorted((base / cfg["images_dir"]).glob("*"))
    images = [p for p in images if p.suffix.lower() in {".jpg", ".jpeg", ".png"}]
    if not images:
        sys.exit(f"مفيش صور في {base / cfg['images_dir']}")
    w, h = cfg.get("video_size", "1080x1920").split("x")
    fps = str(cfg.get("fps", 30))
    spd = str(cfg.get("seconds_per_image", 5))

    resized = base / "images_resized"
    resized.mkdir(exist_ok=True)
    for img in images:
        target = resized / (img.stem + ".png")
        run(["ffmpeg", "-y", "-i", str(img),
             "-vf", f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
                    f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2",
             str(target)], base)

    slides = base / "slides.mp4"
    run(["ffmpeg", "-y", "-framerate", f"1/{spd}", "-pattern_type", "glob",
         "-i", str(resized / "*.png"), "-c:v", "libx264",
         "-pix_fmt", "yuv420p", "-vf", f"fps={fps}", str(slides)], base)

    video = base / "video.mp4"
    run(["ffmpeg", "-y", "-i", str(slides), "-i", str(voice), "-shortest",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", str(video)], base)

    if cfg.get("subtitles") and subs and subs.exists():
        final = base / cfg.get("out", "final.mp4")
        run(["ffmpeg", "-y", "-i", str(video),
             "-vf", f"subtitles={subs.name}", "-c:a", "copy", str(final)], base)
        return final
    return video


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config", help="مسار ملف إعدادات المشروع (JSON)")
    ap.add_argument("--stage", choices=["tts", "subs", "video", "all"], default="all")
    args = ap.parse_args()

    cfg_path = Path(args.config).resolve()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    base = cfg_path.parent

    voice = base / cfg.get("voice_out", "voice.wav")
    subs = None

    if args.stage in ("tts", "all"):
        voice = stage_tts(cfg, base)
    if args.stage in ("subs", "all"):
        subs = stage_subs(cfg, base, voice)
    if args.stage in ("video", "all"):
        final = stage_video(cfg, base, voice, subs)
        print(f"خلص: {final}")


if __name__ == "__main__":
    main()
