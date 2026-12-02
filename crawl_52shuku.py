"""Crawl all pages of 港岛情书 (bjQij) from 52shuku.net into data/novel_zh.json."""

from __future__ import annotations

import concurrent.futures
import html
import json
import re
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

BASE_URL = "https://www.52shuku.net/yanqing/b/bjQij"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)


class _BookConParser(HTMLParser):
    """Extract clean paragraphs from <div class="book_con fix" id="text">."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_book = False
        self.book_depth = 0
        self.skip_depth = 0
        self.in_p = False
        self.current_p: list[str] = []
        self.paragraphs: list[str] = []

    def _has_class(self, attrs: dict[str, str], name: str) -> bool:
        return name in attrs.get("class", "").split()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if not self.in_book:
            if tag == "div" and (attr_map.get("id") == "text" or self._has_class(attr_map, "book_con")):
                self.in_book = True
                self.book_depth = 1
            return

        if tag == "div":
            self.book_depth += 1

        if self.skip_depth > 0:
            if tag not in {"br", "img", "hr", "meta", "link", "input"}:
                self.skip_depth += 1
            return

        if tag in {"script", "style", "ins"}:
            self.skip_depth = 1
            return

        if tag == "p":
            self.in_p = True
            self.current_p = []
        elif tag == "br" and self.in_p:
            self.current_p.append("\n")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if not self.in_book:
            return
        if tag in {"br", "img", "hr", "meta", "link", "input"}:
            return

        if self.skip_depth > 0:
            self.skip_depth -= 1
            return

        if tag == "p" and self.in_p:
            text = "".join(self.current_p)
            text = re.sub(r"[\u3000 \t]+", " ", text).strip()
            if text and not text.startswith("作者：") and "52书库" not in text:
                self.paragraphs.append(text)
            self.in_p = False
            self.current_p = []
        elif tag == "div":
            self.book_depth -= 1
            if self.book_depth <= 0:
                self.in_book = False

    def handle_data(self, data: str) -> None:
        if self.in_book and self.skip_depth == 0 and self.in_p:
            self.current_p.append(data)


def fetch_html(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read().decode("utf-8", errors="replace")


def discover_pages() -> list[tuple[int, str]]:
    index_html = fetch_html(f"{BASE_URL}.html")
    matches = re.findall(r'href="(https://www\.52shuku\.net/yanqing/b/bjQij_(\d+)\.html)"', index_html)
    pages: dict[int, str] = {}
    for url, num_str in matches:
        pages[int(num_str)] = url
    return sorted(pages.items(), key=lambda x: x[0])


def fetch_page(item: tuple[int, str]) -> dict:
    page_num, url = item
    raw = fetch_html(url)
    parser = _BookConParser()
    parser.feed(raw)
    parser.close()
    # Clean trailing author credit if it's a standalone short line
    paras = [p for p in parser.paragraphs if not re.fullmatch(r"李暮夕", p)]
    return {
        "page": page_num,
        "url": url,
        "paragraphs": paras,
        "char_count": sum(len(p) for p in paras),
    }


def main() -> None:
    out_dir = Path(__file__).resolve().parent / "data"
    out_dir.mkdir(parents=True, exist_ok=True)

    pages = discover_pages()
    print(f"Discovered {len(pages)} pages ({pages[0][0]}..{pages[-1][0]})")

    results: list[dict] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        for i, res in enumerate(pool.map(fetch_page, pages), 1):
            results.append(res)
            if i % 30 == 0 or i == len(pages):
                print(f"Crawled {i}/{len(pages)} pages")

    total_chars = sum(r["char_count"] for r in results)
    payload = {
        "title_zh": "港岛情书",
        "title_vi": "Gửi Em Một Bức Thư Tình",
        "author_zh": "李暮夕",
        "author_vi": "Lý Mộ Tịch",
        "source": f"{BASE_URL}.html",
        "total_pages": len(results),
        "total_chars": total_chars,
        "pages": results,
    }
    out_file = out_dir / "novel_zh.json"
    out_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {out_file} ({total_chars:,} Chinese chars)")


if __name__ == "__main__":
    main()
