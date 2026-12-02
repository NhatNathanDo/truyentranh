"""Translate chapters_zh.json into Vietnamese and emit Vercel static data in public/data/."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

# Proper names & domain terms protected via placeholders during Google Translate
GLOSSARY: list[tuple[str, str]] = [
    ("蒋聿成", "Tưởng Úc Thành"),
    ("迟溪", "Trì Khê"),
    ("芮玲玉", "Nhuế Linh Ngọc"),
    ("夏桐", "Hạ Đồng"),
    ("朱睿", "Chu Duệ"),
    ("李暮夕", "Lý Mộ Tịch"),
    ("港岛情书", "Gửi Em Một Bức Thư Tình"),
    ("东信", "Đông Tín"),
    ("港岛", "Cảng Đảo"),
    ("港区", "Cảng Khu"),
    ("蒋先生", "Tưởng tiên sinh"),
    ("迟小姐", "Trì tiểu thư"),
]

GEMINI_SYSTEM_PROMPT = (
    "Bạn là dịch giả tiểu thuyết ngôn tình hiện đại chuyên nghiệp. "
    "Hãy dịch đoạn truyện tiếng Trung sau sang tiếng Việt với văn phong ngôn tình mượt mà, "
    "tự nhiên, giàu cảm xúc, giữ đúng sắc thái tâm lý nhân vật và đối thoại đời thường. "
    "Quy tắc bắt buộc:\n"
    "- Tên nhân vật & địa danh: 迟溪 = Trì Khê, 蒋聿成 = Tưởng Úc Thành, 芮玲玉 = Nhuế Linh Ngọc, "
    "夏桐 = Hạ Đồng, 李暮夕 = Lý Mộ Tịch, 港岛/港区 = Cảng Đảo/Cảng Khu, 东信 = Đông Tín.\n"
    "- Xưng hô nhất quán theo ngữ cảnh (anh – cô, anh – em, chú – cháu, cậu – tớ...).\n"
    "- Trả về JSON array các chuỗi tương ứng đúng số lượng đoạn văn đầu vào, không thêm lời bình."
)


def _protect_glossary(text: str) -> tuple[str, dict[str, str]]:
    mapping: dict[str, str] = {}
    out = text
    for idx, (zh, vi) in enumerate(GLOSSARY):
        if zh in out:
            token = f"ZXQ{idx}QXZ"
            out = out.replace(zh, token)
            mapping[token] = vi
    return out, mapping


def _restore_glossary(text: str, mapping: dict[str, str]) -> str:
    out = text
    for token, vi in mapping.items():
        out = re.sub(re.escape(token), vi, out, flags=re.I)
    return out


def _polish_vi(text: str) -> str:
    text = text.replace("“ ", "“").replace(" ”", "”")
    text = text.replace(' "', ' "').replace('" ', '" ')
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


def translate_google_batch(texts: list[str]) -> list[str]:
    """Translate a list of paragraphs using Google Translate with glossary protection."""
    if not texts:
        return []
    joined = "\n@@@\n".join(texts)
    protected, mapping = _protect_glossary(joined)
    url = (
        "https://translate.googleapis.com/translate_a/single"
        f"?client=gtx&sl=zh-CN&tl=vi&dt=t&q={urllib.parse.quote(protected)}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    translated = "".join(part[0] for part in data[0] if part and part[0])
    restored = _restore_glossary(translated, mapping)
    parts = [p.strip() for p in re.split(r"\s*@@@\s*", restored)]
    if len(parts) != len(texts):
        # Fallback: translate individually if delimiter count drifted
        out: list[str] = []
        for t in texts:
            p_t, m_t = _protect_glossary(t)
            u = (
                "https://translate.googleapis.com/translate_a/single"
                f"?client=gtx&sl=zh-CN&tl=vi&dt=t&q={urllib.parse.quote(p_t)}"
            )
            r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(r, timeout=20) as rsp:
                d = json.loads(rsp.read().decode("utf-8"))
            tr = "".join(pt[0] for pt in d[0] if pt and pt[0])
            out.append(_polish_vi(_restore_glossary(tr, m_t)))
        return out
    return [_polish_vi(p) for p in parts]


def _gemini_endpoints(model: str) -> list[str]:
    return [
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        f"https://aiplatform.googleapis.com/v1/publishers/google/models/{model}:generateContent",
    ]


def translate_gemini_batch(texts: list[str], api_key: str, model: str = "gemini-2.5-flash") -> list[str]:
    """Translate a batch of paragraphs using Gemini API for smooth romance prose."""
    payload = {
        "systemInstruction": {"parts": [{"text": GEMINI_SYSTEM_PROMPT}]},
        "contents": [
            {
                "role": "user",
                "parts": [{"text": json.dumps(texts, ensure_ascii=False)}],
            }
        ],
        "generationConfig": {
            "temperature": 0.4,
            "responseMimeType": "application/json",
        },
    }
    body = json.dumps(payload).encode("utf-8")
    errors: list[str] = []
    data: dict[str, Any] | None = None
    for endpoint in _gemini_endpoints(model):
        req = urllib.request.Request(
            endpoint,
            data=body,
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": api_key,
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace")
            errors.append(f"HTTP {exc.code} from {endpoint}: {err_body}")
            if exc.code not in (403, 404):
                raise RuntimeError(errors[-1]) from exc
    if data is None:
        raise RuntimeError("\n".join(errors) or "Gemini request failed")
    raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
    parsed = json.loads(raw_text)
    if not isinstance(parsed, list) or len(parsed) != len(texts):
        raise ValueError("Gemini output length mismatch")
    return [_polish_vi(str(x)) for x in parsed]


def translate_chapter(
    ch: dict[str, Any],
    gemini_key: str = "",
    model: str = "gemini-2.5-flash",
) -> dict[str, Any]:
    title_zh = ch["title_zh"]
    paras_zh = [
        p for p in ch["paragraphs_zh"]
        if not re.fullmatch(r"(?:晋[/\s]*江[/\s]*文[/\s]*学[/\s]*城|晋江独发)", p.strip())
    ]

    # Translate title
    if title_zh == "Văn án":
        title_vi = "Văn án"
    else:
        m = re.match(r"^第\s*(\d+)\s*章\s*(.*)$", title_zh)
        if m:
            num, sub = m.group(1), m.group(2).strip()
            if sub:
                sub_vi = (
                    translate_gemini_batch([sub], gemini_key, model)[0]
                    if gemini_key
                    else translate_google_batch([sub])[0]
                )
                title_vi = f"Chương {num}: {sub_vi}"
            else:
                title_vi = f"Chương {num}"
        else:
            title_vi = (
                translate_gemini_batch([title_zh], gemini_key, model)[0]
                if gemini_key
                else translate_google_batch([title_zh])[0]
            )

    # Chunk paragraphs to respect URL / token limits
    paras_vi: list[str] = []
    chunk: list[str] = []
    chunk_chars = 0
    max_chars = 3500 if gemini_key else 1200

    for p in paras_zh:
        if chunk and (chunk_chars + len(p) > max_chars or len(chunk) >= (25 if gemini_key else 12)):
            paras_vi.extend(
                translate_gemini_batch(chunk, gemini_key, model)
                if gemini_key
                else translate_google_batch(chunk)
            )
            chunk = []
            chunk_chars = 0
        chunk.append(p)
        chunk_chars += len(p)

    if chunk:
        paras_vi.extend(
            translate_gemini_batch(chunk, gemini_key, model)
            if gemini_key
            else translate_google_batch(chunk)
        )

    return {
        "index": ch["index"],
        "title_zh": title_zh,
        "title_vi": title_vi,
        "paragraphs": paras_vi,
        "word_count": sum(len(p.split()) for p in paras_vi),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gemini-key", default=os.environ.get("GEMINI_API_KEY", ""))
    ap.add_argument("--model", default="gemini-2.5-flash")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--limit", type=int, default=0, help="0 = all chapters")
    ap.add_argument("--slug", default="gui-em-mot-buc-thu-tinh")
    args = ap.parse_args()

    root = Path(__file__).resolve().parent
    src_path = root / "data" / "chapters_zh.json"
    src = json.loads(src_path.read_text(encoding="utf-8"))
    chapters = src["chapters"]
    if args.limit > 0:
        chapters = chapters[: args.limit]

    out_dir = root / "public" / "data" / "novels" / args.slug
    ch_dir = out_dir / "chapters"
    ch_dir.mkdir(parents=True, exist_ok=True)

    mode = f"Gemini ({args.model})" if args.gemini_key else "Google Translate + Glossary"
    print(f"Translating {len(chapters)} chapters using {mode}...")

    index_items: list[dict[str, Any]] = []
    start_t = time.time()

    def _run(ch: dict[str, Any]) -> dict[str, Any]:
        for attempt in range(3):
            try:
                return translate_chapter(ch, gemini_key=args.gemini_key, model=args.model)
            except Exception as exc:
                if attempt == 2:
                    raise
                time.sleep(1.5 * (attempt + 1))
        raise RuntimeError("unreachable")

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for done, res in enumerate(pool.map(_run, chapters), 1):
            (ch_dir / f"{res['index']}.json").write_text(
                json.dumps(res, ensure_ascii=False), encoding="utf-8"
            )
            index_items.append({
                "index": res["index"],
                "title_vi": res["title_vi"],
                "title_zh": res["title_zh"],
                "word_count": res["word_count"],
            })
            if done % 10 == 0 or done == len(chapters):
                elapsed = time.time() - start_t
                print(f"Translated {done}/{len(chapters)} chapters ({elapsed:.1f}s)")

    index_payload = {
        "title_vi": src["title_vi"],
        "title_zh": src["title_zh"],
        "author_vi": src["author_vi"],
        "author_zh": src["author_zh"],
        "source": src["source"],
        "total_chapters": len(index_items),
        "translation_mode": mode,
        "chapters": index_items,
    }
    (out_dir / "index.json").write_text(
        json.dumps(index_payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Done! Wrote {out_dir / 'index.json'} and {len(index_items)} chapter files.")


if __name__ == "__main__":
    main()
