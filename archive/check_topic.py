#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبحث في أرشيف محتوى الصفحة ويتأكد إن الموضوع مش متكرر.

الاستخدام:
    python archive/check_topic.py                # ملخص الأرشيف + آخر ١٠ مواضيع
    python archive/check_topic.py كافيين         # بحث في الموضوع والكابشن
    python archive/check_topic.py --list         # كل المواضيع بالترتيب
    python archive/check_topic.py --type reel    # فلترة بنوع واحد
    python archive/check_topic.py --status published

قبل ما تكتب بوست جديد: دوّر على كلمة الموضوع الأساسية هنا.
لو طلع موجود، يبقى الموضوع اتغطى — غيّره أو اعمله من زاوية مختلفة تمامًا.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "archive.json"

STATUS_AR = {
    "published": "منشور",
    "approved_not_published": "معتمد، مش منشور",
    "draft": "مسودة / مش مؤكد",
    "cancelled": "ملغي",
    "archived": "مؤرشف",
}
TYPE_AR = {
    "post": "بوست",
    "carousel": "كاروسيل",
    "reel": "ريل",
    "video": "فيديو",
    "story": "ستوري",
}

TASHKEEL = re.compile(r"[\u0617-\u061A\u064B-\u0652\u0670\u06D6-\u06ED]")


def norm(text: str) -> str:
    """توحيد بسيط للحروف عشان البحث يلقط الاختلافات في الكتابة."""
    if not text:
        return ""
    t = TASHKEEL.sub("", text)
    t = re.sub("[أإآٱ]", "ا", t)
    t = t.replace("ى", "ي").replace("ة", "ه").replace("ـ", "")
    return t.lower()


def load() -> dict:
    if not DATA.exists():
        sys.exit(f"مش لاقي {DATA}")
    return json.loads(DATA.read_text(encoding="utf-8"))


def line(it: dict) -> str:
    return (f"{it['date']}  {TYPE_AR.get(it['type'], it['type']):8s}  "
            f"{STATUS_AR.get(it['status'], it['status']):18s}  "
            f"{it['topic']}   [{it['id']}]")


def main() -> None:
    ap = argparse.ArgumentParser(description="بحث في أرشيف محتوى الصفحة.")
    ap.add_argument("query", nargs="*", help="كلمة أو أكتر للبحث")
    ap.add_argument("--list", action="store_true", help="كل المواضيع")
    ap.add_argument("--type", help="فلترة بالنوع: post / carousel / reel / video / story")
    ap.add_argument("--status", help="فلترة بالحالة: published / draft / cancelled …")
    a = ap.parse_args()

    doc = load()
    items = doc["items"]

    if a.type:
        items = [i for i in items if i["type"] == a.type]
    if a.status:
        items = [i for i in items if i["status"] == a.status]

    query = " ".join(a.query).strip()

    if query:
        q = norm(query)
        hits = [i for i in items
                if q in norm(i["topic"]) or q in norm(i.get("caption") or "")
                or q in norm(i.get("doctor_note") or "")]
        if not hits:
            print(f"مفيش حاجة في الأرشيف فيها: «{query}»")
            print("يعني الموضوع ده جديد — اتأكد بس إنه مش بصيغة تانية.")
            return
        print(f"⚠️  لقيت {len(hits)} سجل فيها «{query}» — راجعهم قبل ما تكرر الموضوع:\n")
        for it in hits:
            print(" •", line(it))
        return

    if a.list:
        for it in items:
            print(line(it))
        return

    print(f"الأرشيف: {doc['covered_from']} → {doc['covered_to']}  |  {len(items)} سجل\n")
    by_status: dict[str, int] = {}
    by_type: dict[str, int] = {}
    for it in items:
        by_status[it["status"]] = by_status.get(it["status"], 0) + 1
        by_type[it["type"]] = by_type.get(it["type"], 0) + 1
    print("بالحالة:  " + "  |  ".join(f"{STATUS_AR.get(k, k)}: {v}"
                                       for k, v in sorted(by_status.items())))
    print("بالنوع:   " + "  |  ".join(f"{TYPE_AR.get(k, k)}: {v}"
                                      for k, v in sorted(by_type.items())))
    print("\nآخر ١٠ سجلات:")
    for it in items[-10:]:
        print(" •", line(it))


if __name__ == "__main__":
    main()
