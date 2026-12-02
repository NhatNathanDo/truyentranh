"""Split crawled 52shuku pages (data/novel_zh.json) into clean chapters."""

from __future__ import annotations

import json
import re
from pathlib import Path

CHAPTER_RE = re.compile(r"^(第\s*\d+\s*章(?:\s+.*)?|番外(?:\s*[:：]?\s*.*)?)$")


def split_chapters(novel_zh_path: Path, out_path: Path) -> list[dict]:
    data = json.loads(novel_zh_path.read_text(encoding="utf-8"))
    all_paras: list[str] = []
    for page in data["pages"]:
        all_paras.extend(page["paragraphs"])

    chapters: list[dict] = []
    current_title = "Văn án"
    current_paras: list[str] = []

    for p in all_paras:
        if CHAPTER_RE.match(p):
            if current_paras:
                chapters.append({
                    "index": len(chapters),
                    "title_zh": current_title,
                    "paragraphs_zh": current_paras,
                })
            current_title = p
            current_paras = []
        else:
            current_paras.append(p)

    if current_paras:
        chapters.append({
            "index": len(chapters),
            "title_zh": current_title,
            "paragraphs_zh": current_paras,
        })

    out_path.write_text(
        json.dumps(
            {
                "title_zh": data["title_zh"],
                "title_vi": data["title_vi"],
                "author_zh": data["author_zh"],
                "author_vi": data["author_vi"],
                "source": data["source"],
                "total_chapters": len(chapters),
                "chapters": chapters,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    return chapters


if __name__ == "__main__":
    root = Path(__file__).resolve().parent / "data"
    chs = split_chapters(root / "novel_zh.json", root / "chapters_zh.json")
    print(f"Total chapters: {len(chs)}")
    for c in chs[:5]:
        print(f"  [{c['index']}] {c['title_zh']} ({len(c['paragraphs_zh'])} paras)")
    print("  ...")
    for c in chs[-3:]:
        print(f"  [{c['index']}] {c['title_zh']} ({len(c['paragraphs_zh'])} paras)")
