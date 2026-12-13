# Content-Creation-Infrastructure

بنية تحتية لصناعة المحتوى: أفكار، بحث، سكريبت، صوت، صور، وفيديو — كلها بأدوات **مجانية ومفتوحة المصدر** تشتغل على جهازك، من غير أي اشتراك أو مفتاح API مدفوع.

## إيه اللي جوه

| الفولدر | بيعمل إيه |
|---|---|
| [`Scripts/`](Scripts/README.md) | توليد الأفكار، البحث، وكتابة السكريبت |
| [`Audio/`](Audio/README.md) | تحويل النص لصوت، تفريغ الصوت لنص، تحسين الصوت |
| [`Visuals/`](Visuals/README.md) | توليد الصور، إزالة الخلفية، معالجة الصور |
| [`Video_Automation/`](Video_Automation/README.md) | مونتاج برمجي، ترجمة ودمج الدبلجة، إنتاج الفيديو |
| [`templates/`](templates/README.md) | قوالب تشغيل جاهزة تتستدعى في أي مشروع |

## الأدوات (كلها متحقق منها)

كل أداة هنا اتأكدنا من مستودعها على GitHub بتاريخ **13 ديسمبر 2026**: المستودع شغال، مش مؤرشف، وآخر تحديث له قريب. التراخيص كلها من نوع MIT أو Apache-2.0 أو GPL، يعني استخدام مجاني حتى في الشغل التجاري مع الالتزام بشروط الترخيص.

### 1) Scripts — الأفكار والبحث والسكريبت

| الأداة | اللينك | الترخيص | آخر تحديث | بنستخدمها في إيه |
|---|---|---|---|---|
| Ollama | https://github.com/ollama/ollama | MIT | 2026-12-13 | تشغيل موديلات لغوية محليًا (Qwen / Gemma / Llama) لتوليد الأفكار وكتابة السكريبت |
| llama.cpp | https://github.com/ggml-org/llama.cpp | MIT | 2026-12-13 | نفس الشغل بس أخف وأسرع على أجهزة من غير كارت شاشة قوي |
| CrewAI | https://github.com/crewAIInc/crewAI | MIT | 2026-12-12 | تنسيق «فريق» وكلاء: واحد بيبحث، واحد بيكتب، واحد بيراجع |
| GPT Researcher | https://github.com/assafelovic/gpt-researcher | Apache-2.0 | 2026-11-28 | بحث عميق وتجميع مصادر مع روابط |
| Crawl4AI | https://github.com/unclecode/crawl4ai | Apache-2.0 | 2026-11-30 | سحب محتوى صفحات الويب وتحويله لنص منظم |
| MarkItDown | https://github.com/microsoft/markitdown | MIT | 2026-12-03 | تحويل PDF وWord وPowerPoint لماركداون قبل ما الموديل يقرأها |
| Firecrawl | https://github.com/firecrawl/firecrawl | AGPL-3.0 | 2026-12-13 | كشط مواقع كاملة (اختياري — ترخيصه AGPL، أشد من GPL) |

### 2) Audio — الصوت

| الأداة | اللينك | الترخيص | آخر تحديث | بنستخدمها في إيه |
|---|---|---|---|---|
| Whisper | https://github.com/openai/whisper | MIT | 2026-08-31 | تفريغ أي صوت/فيديو لنص مع توقيتات |
| faster-whisper | https://github.com/SYSTRAN/faster-whisper | MIT | 2026-11-25 | نفس التفريغ بس أسرع وأقل استهلاك للذاكرة |
| Piper (piper1-gpl) | https://github.com/OHF-Voice/piper1-gpl | GPL-3.0 | 2026-12-12 | تحويل النص لصوت طبيعي بدون إنترنت |
| RVC | https://github.com/RVC-Project/Retrieval-based-Voice-Conversion-WebUI | MIT | 2026-08-04 | تحويل الصوت لبصمة صوت معينة بعد تدريب قصير |
| FFmpeg (فلاتر الصوت) | https://github.com/FFmpeg/FFmpeg | LGPL-2.1+ / GPL-2.0+ | 2026-12-13 | تنظيف الضوضاء (`afftdn`) وضبط مستوى الصوت (`loudnorm`) |

### 3) Visuals — الصور

| الأداة | اللينك | الترخيص | آخر تحديث | بنستخدمها في إيه |
|---|---|---|---|---|
| ComfyUI | https://github.com/Comfy-Org/ComfyUI | GPL-3.0 | 2026-12-13 | توليد صور ومعالجة بالـworkflow (nodes) — المحرك الأساسي |
| InvokeAI | https://github.com/invoke-ai/InvokeAI | Apache-2.0 | 2026-12-12 | واجهة جاهزة لتوليد وتعديل الصور |
| Diffusers | https://github.com/huggingface/diffusers | Apache-2.0 | 2026-12-11 | مكتبة بايثون لتوليد الصور جوه السكريبتات |
| rembg | https://github.com/danielgatis/rembg | MIT | 2026-12-04 | إزالة الخلفية من الصور |

### 4) Video_Automation — الفيديو

| الأداة | اللينك | الترخيص | آخر تحديث | بنستخدمها في إيه |
|---|---|---|---|---|
| FFmpeg | https://github.com/FFmpeg/FFmpeg | LGPL-2.1+ / GPL-2.0+ | 2026-12-13 | المونتاج والدمج والضغط واستخراج الصوت |
| MoviePy | https://github.com/Zulko/moviepy | MIT | 2026-08-26 | مونتاج برمجي ببايثون: تقطيع، تراكب نص، تركيب مقاطع |
| pyVideoTrans | https://github.com/jianchang512/pyvideotrans | GPL-3.0 | 2026-12-13 | ترجمة الفيديو ودمج الدبلجة والترجمة النصية |
| yt-dlp | https://github.com/yt-dlp/yt-dlp | Unlicense | 2026-12-13 | تنزيل مواد مرجعية من الإنترنت |

> ملاحظة تراخيص: GPL/AGPL معناها إنك لو وزّعت نسخة معدّلة من الأداة نفسها لازم تشارك الكود. استخدامك ليها في إنتاج محتوى عادي مش بيلزمك تفتح محتواك.

## إزاي تبدأ

1. نزّل الأدوات اللي محتاجها من اللينكات فوق (كل واحدة فيها تعليمات التثبيت).
2. ثبّت المتطلبات الأساسية: `Python 3.10+` و`FFmpeg` على الـPATH.
3. ابدأ من `templates/` — كل قالب فيه الخطوات والأوامر جاهزة.
4. أول مرة: جرّب `templates/01_script_to_voice.md` لوحده لحد ما الصوت يطلع، وبعدها كمّل على الفيديو.

## قاعدة الأمان

- مفيش أي مفتاح API أو توكن أو باسورد في المستودع — ولا حتى في الأمثلة.
- أي مفتاح بتحتاجه أداة خارجية يتخزن في متغير بيئة على جهازك، مش في ملف جوه المشروع.
- القوالب بتقرأ الإعدادات من متغيرات البيئة أو من ملف `.env` مستثنى في `.gitignore`.

## الترخيص

كل أداة بترخيصها المذكور في الجدول. المحتوى والقوالب اللي في المستودع ده اتعملت للاستخدام الداخلي في المشاريع الجاية.
