# Visuals — الصور

توليد صور، إزالة خلفية، ومعالجة دفعية.

## الأدوات

- **ComfyUI** (GPL-3.0) — https://github.com/Comfy-Org/ComfyUI — المحرك الأساسي: workflows بالـnodes، وتشغيل من الـAPI.
- **InvokeAI** (Apache-2.0) — https://github.com/invoke-ai/InvokeAI — واجهة جاهزة لو مش عايز تبني workflow.
- **Diffusers** (Apache-2.0) — https://github.com/huggingface/diffusers — توليد جوه سكريبت بايثون.
- **rembg** (MIT) — https://github.com/danielgatis/rembg — إزالة الخلفية.

## خطوات

```bash
# إزالة خلفية لصورة واحدة
rembg i input.jpg output.png

# إزالة خلفية لفولدر كامل
rembg p images/ images_out/
```

## نصائح عملية

- ثبّت الـworkflow مرة واحدة في ComfyUI واحفظه كـJSON في `templates/` عشان تعيد استخدامه.
- خلّي مقاس الصور ثابت (1080×1920 للريلز، 1080×1080 للبوست) قبل التوليد، مش بعده.
- سجّل الـprompt والـseed مع كل صورة — ده اللي يخليك تعيد نفس النتيجة.
