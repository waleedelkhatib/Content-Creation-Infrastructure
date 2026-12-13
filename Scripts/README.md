# Scripts — الأفكار والبحث والسكريبت

الفولدر ده مسؤول عن أول مرحلة: من فكرة خام → سكريبت جاهز يتقرأ بصوت.

## الأدوات

- **Ollama** (MIT) — https://github.com/ollama/ollama — تشغيل الموديلات محليًا.
  ```bash
  ollama run qwen3            # توليد أفكار وسكريبت
  ollama run gemma3           # بديل أخف
  ```
- **llama.cpp** (MIT) — https://github.com/ggml-org/llama.cpp — نفس الشغل على أجهزة ضعيفة.
- **CrewAI** (MIT) — https://github.com/crewAIInc/crewAI — فريق وكلاء: باحث + كاتب + مراجع.
- **GPT Researcher** (Apache-2.0) — https://github.com/assafelovic/gpt-researcher — بحث بمصادر وروابط.
- **Crawl4AI** (Apache-2.0) — https://github.com/unclecode/crawl4ai — سحب صفحة ويب كنص منظم.
- **MarkItDown** (MIT) — https://github.com/microsoft/markitdown — تحويل PDF/Office لماركداون.
- **Firecrawl** (AGPL-3.0, اختياري) — https://github.com/firecrawl/firecrawl — كشط مواقع كاملة.

## سير الشغل المعتاد

1. **الفكرة**: ٥ عناوين مقترحة بزاوية واضحة (`ollama run qwen3`).
2. **البحث**: ٣ مصادر على الأقل لكل عنوان، مع اللينك (GPT Researcher أو Crawl4AI).
3. **السكريبت**: مقدمة ٣ ثواني، جسم، خاتمة بدعوة واحدة واضحة.
4. **المراجعة**: تأكد إن كل رقم أو ادعاء في السكريبت له مصدر مكتوب.
5. **التسليم**: احفظ السكريبت في `project/script.md` وبعده روح على `Audio/`.

## قاعدة

أي معلومة طبية أو رقمية لازم تتراجع من مصدر موثوق قبل ما تتقال. الموديل المحلي بيساعد في الصياغة، مش بديل عن المراجعة.
