#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مصنع الريلز — يبني ريل عمودي 1080×1920 من نص + ملفات صوت + صور.

بياخد:
  • نص السكريبت مقسّم سطور، وكل سطر معاه ملف الصوت بتاعه.
  • صور، بتتبدل مع الصوت (كل ما سطر جديد يبدأ).
  • لوجو ثابت فوق الشمال في كل الفريمات.

وبيطلع:
  • MP4 عمودي 1080×1920 بترجمة عربية محروقة (مش ملف ترجمة منفصل).

الاستخدام:
    python factory/make_reel.py factory/examples/demo.json
    python factory/make_reel.py مشروع.json --out out/reel.mp4
    python factory/make_reel.py مشروع.json --dry-run     # يطبع الأمر من غير تنفيذ

المتطلبات: ffmpeg وffprobe على الـPATH، ونسخة ffmpeg فيها libass
(كل نسخ ffmpeg الحديثة فيها libass، وبتشيّك عليها السكربت لوحده).

مفيش أي مكتبة بايثون خارجية مطلوبة.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

# ---------------------------------------------------------------- أدوات صغيرة


def die(msg: str) -> "None":
    sys.exit("خطأ: " + msg)


def run(cmd: list[str], cwd: str | None = None, quiet: bool = True) -> None:
    res = subprocess.run(cmd, cwd=cwd, text=True,
                         stdout=subprocess.PIPE if quiet else None,
                         stderr=subprocess.PIPE if quiet else None)
    if res.returncode != 0:
        if quiet and res.stderr:
            print(res.stderr[-4000:], file=sys.stderr)
        die(f"فشل الأمر (كود {res.returncode}): {' '.join(cmd[:6])} …")


def need(tool: str) -> None:
    if shutil.which(tool) is None:
        die(f"مش لاقي `{tool}`. ثبّت ffmpeg وحطه على الـPATH.")


def duration_of(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True, capture_output=True)
    if out.returncode != 0 or not out.stdout.strip():
        die(f"مش قادر أقرأ مدة الصوت: {path}")
    return float(out.stdout.strip())


def ttf_family(path: Path) -> str | None:
    """يقرأ اسم عائلة الخط من جدول name جوه ملف TTF (من غير مكتبات خارجية)."""
    try:
        data = path.read_bytes()
        if data[:4] not in (b"\x00\x01\x00\x00", b"true", b"ttcf"):
            return None
        num_tables = struct.unpack(">H", data[4:6])[0]
        name_off = name_len = None
        for i in range(num_tables):
            rec = 12 + i * 16
            tag = data[rec:rec + 4]
            off, length = struct.unpack(">II", data[rec + 8:rec + 16])
            if tag == b"name":
                name_off, name_len = off, length
        if name_off is None:
            return None
        count, str_off = struct.unpack(">HH", data[name_off + 2:name_off + 6])
        best = None
        for i in range(count):
            r = name_off + 6 + i * 12
            pid, eid, lid, nid, ln, off = struct.unpack(">HHHHHH", data[r:r + 12])
            if nid != 1:                      # 1 = اسم العائلة
                continue
            raw = data[name_off + str_off + off: name_off + str_off + off + ln]
            if pid == 3:                      # Windows / UTF-16BE
                txt = raw.decode("utf-16-be", "ignore")
            elif pid == 1:                    # Mac / ASCII
                txt = raw.decode("latin-1", "ignore")
            else:
                continue
            if txt.strip():
                best = txt.strip()
                if pid == 3:
                    break
        return best
    except Exception:
        return None


# ---------------------------------------------------------------- الترجمة (ASS)


def ass_time(t: float) -> str:
    if t < 0:
        t = 0
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def wrap_text(text: str, max_chars: int) -> str:
    """يقسّم السطر على أسطر بصرية قصيرة ويوصلهم بـ \\N (اللي بيقرأه ASS)."""
    words = text.replace("\r", "").split()
    if not words:
        return ""
    visual: list[str] = []
    cur = ""
    for w in words:
        cand = (cur + " " + w).strip()
        if len(cand) <= max_chars or not cur:
            cur = cand
        else:
            visual.append(cur)
            cur = w
    if cur:
        visual.append(cur)
    return "\\N".join(visual)


def build_ass(lines: list[dict], style: dict) -> str:
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {style['width']}
PlayResY: {style['height']}
WrapStyle: 0
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Reel,{style['font_name']},{style['font_size']},{style['primary']},{style['primary']},{style['outline']},{style['back']},-1,0,0,0,100,100,0,0,{style['border_style']},{style['outline_w']},0,2,{style['margin_lr']},{style['margin_lr']},{style['margin_v']},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    for ln in lines:
        start, end, text = ln["start"], ln["end"], ln["text"]
        if not text.strip():
            continue
        body = wrap_text(text, style["max_chars"]).replace("{", "(").replace("}", ")")
        events.append(
            f"Dialogue: 0,{ass_time(start)},{ass_time(max(end - 0.05, start + 0.2))},"
            f"Reel,,0,0,0,,{{\\fad({style['fade']},{style['fade']})}}{body}")
    return header + "\n".join(events) + "\n"


# ---------------------------------------------------------------- المشروع


def load_project(path: Path) -> dict:
    try:
        cfg = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        die(f"ملف المشروع مش JSON سليم: {e}")
    base = path.parent
    if cfg.get("out") and not os.path.isabs(cfg["out"]):
        cfg["out"] = str((base / cfg["out"]).resolve())
    for key in ("logo", "font", "music"):
        if cfg.get(key):
            cfg[key] = str((base / cfg[key]).resolve()) if not os.path.isabs(cfg[key]) else cfg[key]
    cfg["images"] = [str((base / p).resolve()) if not os.path.isabs(p) else p
                     for p in cfg.get("images", [])]
    for ln in cfg.get("lines", []):
        if ln.get("audio"):
            ln["audio"] = str((base / ln["audio"]).resolve()) if not os.path.isabs(ln["audio"]) else ln["audio"]
        if ln.get("image"):
            ln["image"] = str((base / ln["image"]).resolve()) if not os.path.isabs(ln["image"]) else ln["image"]
    return cfg


def build(cfg: dict, out_path: Path, fps: int, width: int, height: int,
          dry_run: bool, keep_workdir: bool) -> None:
    lines = cfg.get("lines") or []
    images = cfg.get("images") or []
    if not lines:
        die("مفيش سطور في المشروع (lines).")
    if not images and not any(ln.get("image") for ln in lines):
        die("مفيش صور في المشروع (images).")
    logo = cfg.get("logo")
    if not logo:
        die("مفيش لوجو في المشروع (logo) — اللوجو شرط في كل الريلز.")

    # 1) مدة كل سطر من الصوت بتاعه + ترتيب الصور
    t = 0.0
    timeline = []
    for idx, ln in enumerate(lines):
        audio = ln.get("audio")
        if not audio:
            die(f"السطر {idx + 1} مالوش ملف صوت.")
        d = duration_of(Path(audio))
        if d <= 0.05:
            die(f"ملف الصوت فاضي: {audio}")
        timeline.append({"text": ln.get("text", ""), "audio": audio,
                         "start": t, "end": t + d, "dur": d, "image": ln.get("image")})
        t += d
    total = t

    if not all(x["image"] for x in timeline):
        n_img = len(images)
        for i, item in enumerate(timeline):
            if not item["image"]:
                item["image"] = images[min(n_img - 1, int(i * n_img / len(timeline)))]
        used = {x["image"] for x in timeline}
        unused = [p for p in images if p not in used]
        if unused:
            print(f"تنبيه: {len(unused)} صورة مش مستخدمة (عدد الصور أكبر من عدد السطور).")

    # 2) شرائح الصور: كل ما الصورة تتغير، شريحة جديدة
    segments: list[dict] = []
    for item in timeline:
        if segments and segments[-1]["image"] == item["image"]:
            segments[-1]["end"] = item["end"]
        else:
            segments.append({"image": item["image"], "start": item["start"], "end": item["end"]})
    for seg in segments:
        seg["dur"] = seg["end"] - seg["start"]

    # 3) الاستايل
    font_path = Path(cfg["font"]) if cfg.get("font") else None
    font_name = cfg.get("font_name")
    if font_path and font_path.exists() and not font_name:
        font_name = ttf_family(font_path)
    font_name = font_name or "Noto Sans Arabic"

    st = {
        "width": width, "height": height,
        "font_name": font_name,
        "font_size": int(cfg.get("font_size", 62)),
        "primary": cfg.get("primary_colour", "&H00FFFFFF"),
        "outline": cfg.get("outline_colour", "&H00301B3D"),
        "back": cfg.get("back_colour", "&H80000000"),
        "border_style": int(cfg.get("border_style", 1)),
        "outline_w": int(cfg.get("outline_width", 4)),
        "margin_lr": int(cfg.get("margin_lr", 70)),
        "margin_v": int(cfg.get("margin_v", 300)),
        "max_chars": int(cfg.get("max_chars", 26)),
        "fade": int(cfg.get("fade_ms", 150)),
    }

    work = Path(tempfile.mkdtemp(prefix="reel-"))
    fonts_dir = work / "fonts"
    fonts_dir.mkdir()
    if font_path and font_path.exists():
        shutil.copy(font_path, fonts_dir / font_path.name)

    (work / "subs.ass").write_text(build_ass(timeline, st), encoding="utf-8")

    # 4) أمر ffmpeg
    cmd = ["ffmpeg", "-hide_banner", "-y"]
    for seg in segments:
        cmd += ["-loop", "1", "-t", f"{seg['dur']:.3f}", "-i", seg["image"]]
    logo_idx = len(segments)
    cmd += ["-i", logo]
    audio_start = logo_idx + 1
    for item in timeline:
        cmd += ["-i", item["audio"]]
    music = cfg.get("music")
    music_idx = None
    if music:
        music_idx = audio_start + len(timeline)
        cmd += ["-stream_loop", "-1", "-i", music]

    f = []
    for i, seg in enumerate(segments):
        f.append(
            f"[{i}:v]scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height},setsar=1,fps={fps},format=yuv420p[v{i}]")
    concat_in = "".join(f"[v{i}]" for i in range(len(segments)))
    f.append(f"{concat_in}concat=n={len(segments)}:v=1:a=0[bg]")
    f.append("[bg]ass=subs.ass:fontsdir=fonts[sub]")

    logo_w = int(cfg.get("logo_width", 200))
    margin = int(cfg.get("logo_margin", 40))
    f.append(f"[{logo_idx}:v]scale={logo_w}:-1[lg]")
    f.append(f"[sub][lg]overlay={margin}:{margin}:format=auto[outv]")

    for i in range(len(timeline)):
        f.append(f"[{audio_start + i}:a]aformat=sample_fmts=fltp:sample_rates=48000:"
                 f"channel_layouts=stereo[a{i}]")
    a_in = "".join(f"[a{i}]" for i in range(len(timeline)))
    f.append(f"{a_in}concat=n={len(timeline)}:v=0:a=1[voice]")
    if music_idx is not None:
        vol = float(cfg.get("music_volume", 0.08))
        f.append(f"[{music_idx}:a]aformat=sample_fmts=fltp:sample_rates=48000:"
                 f"channel_layouts=stereo,volume={vol}[bed]")
        f.append(f"[voice][bed]amix=inputs=2:duration=first:dropout_transition=0[aout]")
    else:
        f.append("[voice]anull[aout]")

    cmd += ["-filter_complex", ";".join(f),
            "-map", "[outv]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", cfg.get("preset", "medium"),
            "-crf", str(cfg.get("crf", 20)), "-pix_fmt", "yuv420p",
            "-profile:v", "high", "-level", "4.1",
            "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
            "-t", f"{total:.3f}", "-r", str(fps),
            "-movflags", "+faststart", str(out_path)]

    print(f"سطور: {len(timeline)} | صور: {len(segments)} شرائح | مدة: {total:.2f} ثانية")
    if dry_run:
        print("\n".join(cmd))
        print("\n--- subs.ass ---")
        print((work / "subs.ass").read_text(encoding="utf-8"))
        return

    run(cmd, cwd=str(work), quiet=False)

    if not keep_workdir:
        shutil.rmtree(work, ignore_errors=True)

    # 5) تحقق من الناتج
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,codec_name",
         "-show_entries", "format=duration", "-of", "json", str(out_path)],
        text=True, capture_output=True)
    info = json.loads(probe.stdout or "{}")
    st0 = (info.get("streams") or [{}])[0]
    got_d = float(info.get("format", {}).get("duration", 0) or 0)
    ok = (st0.get("width") == width and st0.get("height") == height
          and abs(got_d - total) <= 0.5)
    print(f"الناتج: {out_path} | {st0.get('width')}×{st0.get('height')} | "
          f"{got_d:.2f} ثانية | {st0.get('codec_name')} | "
          f"{out_path.stat().st_size / 1_048_576:.1f} ميجا")
    if not ok:
        die("الناتج مش مطابق للمطلوب (مقاس أو مدة). بص على اللوج فوق.")


def main() -> None:
    ap = argparse.ArgumentParser(description="مصنع الريلز: نص + صوت + صور ← MP4 عمودي بترجمة عربية ولوجو.")
    ap.add_argument("project", help="ملف المشروع (JSON)")
    ap.add_argument("--out", help="مسار ملف الـMP4 الناتج (بيغلب out اللي في المشروع)")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--width", type=int, default=1080)
    ap.add_argument("--height", type=int, default=1920)
    ap.add_argument("--dry-run", action="store_true", help="يطبع أمر ffmpeg والترجمة من غير تنفيذ")
    ap.add_argument("--keep-workdir", action="store_true", help="يسيب ملفات الشغل المؤقتة")
    a = ap.parse_args()

    need("ffmpeg")
    need("ffprobe")
    if "libass" not in subprocess.run(["ffmpeg", "-hide_banner", "-version"],
                                      text=True, capture_output=True).stdout:
        die("نسخة ffmpeg دي مش فيها libass، فالترجمة المحروقة مش هتشتغل. "
            "نزّل نسخة ffmpeg فيها --enable-libass.")

    proj = Path(a.project)
    if not proj.exists():
        die(f"مش لاقي ملف المشروع: {proj}")
    cfg = load_project(proj)
    out = Path(a.out or cfg.get("out") or "out/reel.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    build(cfg, out, a.fps, a.width, a.height, a.dry_run, a.keep_workdir)


if __name__ == "__main__":
    main()
