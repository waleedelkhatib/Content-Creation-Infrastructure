# Audio — الصوت

من نص → تعليق صوتي، ومن صوت → نص، مع تحسين الجودة.

## الأدوات

- **Piper (piper1-gpl)** (GPL-3.0) — https://github.com/OHF-Voice/piper1-gpl — تحويل النص لصوت محلي بدون إنترنت.
  ```bash
  python -m piper --model ar_JO-kareem-medium --output_file voice.wav < script.txt
  ```
- **Whisper** (MIT) — https://github.com/openai/whisper — تفريغ صوتي بتوقيتات.
  ```bash
  whisper voice.wav --model medium --language ar --output_format srt
  ```
- **faster-whisper** (MIT) — https://github.com/SYSTRAN/faster-whisper — نفس التفريغ أسرع.
- **RVC** (MIT) — https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI — تحويل البصمة الصوتية (بعد موافقة صاحب الصوت).
- **FFmpeg filters** (LGPL/GPL) — https://github.com/FFmpeg/FFmpeg — تنظيف ضوضاء وضبط مستوى.

## خطوات التحسين

```bash
# تنظيف ضوضاء خفيف
ffmpeg -i voice.wav -af "afftdn=nf=-25" -ar 48000 clean.wav

# ضبط المستوى لمعيار البودكاست/اليوتيوب (-16 LUFS)
ffmpeg -i clean.wav -af "loudnorm=I=-16:TP=-1.5:LRA=11" final.wav
```

## قاعدة

متحاولش تقلّد صوت شخص حقيقي من غير إذنه المكتوب. RVC للبصمات اللي عندك حق استخدامها بس.
