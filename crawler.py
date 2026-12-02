"""Crawler and HTML parser for novelbiz.art text novels."""

from __future__ import annotations

import html
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from typing import Any


DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)


class _NovelbizHTMLParser(HTMLParser):
    """DOM-aware HTML parser tailored for novelbiz.art chapter pages."""

    VOID_TAGS = {
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr",
    }

    def __init__(self, base_url: str = "") -> None:
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.stack: list[tuple[str, dict[str, str]]] = []

        self.page_title = ""
        self.novel_title = ""
        self.novel_url = ""
        self.chapter_title = ""
        self.prev_url = ""
        self.next_url = ""

        self.is_locked = False
        self._lock_text_parts: list[str] = []

        self._in_title = False
        self._in_novel_title = False
        self._in_chapter_title = False
        self._in_lock_text = False

        self._chapter_c_depth: int | None = None
        self._skip_depth: int | None = None
        self._current_p: list[str] = []
        self.paragraphs: list[str] = []

        self._current_a_href: str | None = None
        self._current_a_text: list[str] = []

        self._in_pc_list_depth: int | None = None
        self._list_item_href: str | None = None
        self._list_item_title: list[str] = []
        self._in_list_item_title = False
        self._list_item_locked = False
        self.chapters: list[dict[str, Any]] = []
        self._seen_chapter_urls: set[str] = set()

    @staticmethod
    def _attrs_dict(attrs: list[tuple[str, str | None]]) -> dict[str, str]:
        return {k.lower(): (v or "") for k, v in attrs}

    @staticmethod
    def _has_class(attrs: dict[str, str], cls_name: str) -> bool:
        classes = attrs.get("class", "").split()
        return cls_name in classes

    def _abs_url(self, href: str) -> str:
        href = href.strip()
        if not href:
            return ""
        if self.base_url:
            return urllib.parse.urljoin(self.base_url, href)
        return href

    def _flush_paragraph(self) -> None:
        raw = "".join(self._current_p)
        self._current_p.clear()
        # Collapse internal runs of spaces/tabs while keeping explicit line breaks
        lines = [re.sub(r"[ \t\r\f\v]+", " ", line).strip() for line in raw.split("\n")]
        cleaned = "\n".join(line for line in lines if line)
        if cleaned:
            self.paragraphs.append(cleaned)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attr_map = self._attrs_dict(attrs)
        is_void = tag in self.VOID_TAGS

        if not is_void:
            self.stack.append((tag, attr_map))
        depth = len(self.stack)

        if tag == "title" and not self.page_title:
            self._in_title = True

        if tag == "a" and self._has_class(attr_map, "content-title-a"):
            self._in_novel_title = True
            if not self.novel_url and attr_map.get("href"):
                self.novel_url = self._abs_url(attr_map["href"])

        if tag == "h1" and self._has_class(attr_map, "watch-chapter-title"):
            self._in_chapter_title = True

        # Detect chapter content container
        if (
            self._chapter_c_depth is None
            and tag == "div"
            and (attr_map.get("id") == "chapter-c" or self._has_class(attr_map, "chapter-c"))
        ):
            self._chapter_c_depth = depth

        if self._chapter_c_depth is not None:
            if self._has_class(attr_map, "box-lock") or self._has_class(attr_map, "btn-unlock"):
                self.is_locked = True
            if self._has_class(attr_map, "lock-text"):
                self._in_lock_text = True
            if self._skip_depth is None and (
                tag in {"script", "style", "noscript", "button"}
                or self._has_class(attr_map, "box-lock")
                or self._has_class(attr_map, "mask")
                or self._has_class(attr_map, "ads")
            ):
                if not is_void:
                    self._skip_depth = depth

            if self._skip_depth is None:
                if tag == "br":
                    self._current_p.append("\n")
                elif tag in {"p", "div"} and self._current_p:
                    self._flush_paragraph()

        # Track <a> links for prev/next chapter navigation
        if tag == "a":
            self._current_a_href = attr_map.get("href", "")
            self._current_a_text = []

        # Track PC chapter list
        if (
            self._in_pc_list_depth is None
            and tag == "div"
            and self._has_class(attr_map, "watch-chapter-list-pc")
        ):
            self._in_pc_list_depth = depth

        if self._in_pc_list_depth is not None:
            if tag == "a" and attr_map.get("href"):
                self._list_item_href = self._abs_url(attr_map["href"])
                self._list_item_title = []
                self._list_item_locked = False
            elif self._list_item_href is not None:
                if self._has_class(attr_map, "chapter-item-title-text"):
                    self._in_list_item_title = True
                if self._has_class(attr_map, "lock-icon"):
                    style = attr_map.get("style", "").replace(" ", "").lower()
                    if "display:none" not in style:
                        self._list_item_locked = True

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in self.VOID_TAGS:
            return

        # Pop matching tag from stack
        popped_depth = len(self.stack)
        if self.stack:
            for idx in range(len(self.stack) - 1, -1, -1):
                if self.stack[idx][0] == tag:
                    popped_depth = idx + 1
                    del self.stack[idx:]
                    break

        if tag == "title":
            self._in_title = False
        if tag == "a" and self._in_novel_title:
            self._in_novel_title = False
        if tag == "h1" and self._in_chapter_title:
            self._in_chapter_title = False
        if self._in_lock_text and tag == "div":
            self._in_lock_text = False

        if self._skip_depth is not None and popped_depth <= self._skip_depth:
            self._skip_depth = None

        if self._chapter_c_depth is not None:
            if tag in {"p", "div"} and self._skip_depth is None:
                self._flush_paragraph()
            if popped_depth <= self._chapter_c_depth:
                self._flush_paragraph()
                self._chapter_c_depth = None

        if tag == "a" and self._current_a_href is not None:
            link_text = re.sub(r"\s+", " ", "".join(self._current_a_text)).strip().lower()
            href = self._abs_url(self._current_a_href)
            if href and "chương trước" in link_text and not self.prev_url:
                self.prev_url = href
            elif href and "chương sau" in link_text and not self.next_url:
                self.next_url = href
            self._current_a_href = None
            self._current_a_text = []

        if self._in_pc_list_depth is not None:
            if tag == "span" and self._in_list_item_title:
                self._in_list_item_title = False
            if tag == "a" and self._list_item_href is not None:
                ch_title = re.sub(r"\s+", " ", "".join(self._list_item_title)).strip()
                if self._list_item_href not in self._seen_chapter_urls:
                    self._seen_chapter_urls.add(self._list_item_href)
                    self.chapters.append({
                        "title": ch_title or self._list_item_href,
                        "url": self._list_item_href,
                        "locked": self._list_item_locked,
                    })
                self._list_item_href = None
                self._list_item_title = []
            if popped_depth <= self._in_pc_list_depth:
                self._in_pc_list_depth = None

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.page_title += data
        if self._in_novel_title:
            self.novel_title += data
        if self._in_chapter_title:
            self.chapter_title += data
        if self._in_lock_text:
            self._lock_text_parts.append(data)
        if self._current_a_href is not None:
            self._current_a_text.append(data)
        if self._in_list_item_title:
            self._list_item_title.append(data)
        if self._chapter_c_depth is not None and self._skip_depth is None:
            self._current_p.append(data)


def parse_novelbiz_html(html_text: str, source_url: str = "") -> dict[str, Any]:
    """Parse a novelbiz.art chapter HTML document into structured data."""
    parser = _NovelbizHTMLParser(base_url=source_url)
    parser.feed(html_text)
    parser.close()

    page_title = re.sub(r"\s+", " ", html.unescape(parser.page_title)).strip()
    novel_title = re.sub(r"\s+", " ", html.unescape(parser.novel_title)).strip()
    chapter_title = re.sub(r"\s+", " ", html.unescape(parser.chapter_title)).strip()

    if not novel_title and " - " in page_title:
        novel_title = page_title.split(" - ", 1)[0].strip()
    if not chapter_title and page_title:
        chapter_title = page_title

    lock_message = re.sub(r"\s+", " ", " ".join(parser._lock_text_parts)).strip()
    content_text = "\n\n".join(parser.paragraphs)

    return {
        "url": source_url,
        "novel_title": novel_title,
        "novel_url": parser.novel_url,
        "chapter_title": chapter_title,
        "is_locked": parser.is_locked and not bool(parser.paragraphs),
        "lock_message": lock_message,
        "paragraphs": parser.paragraphs,
        "content": content_text,
        "word_count": len(content_text.split()) if content_text else 0,
        "prev_url": parser.prev_url,
        "next_url": parser.next_url,
        "chapters": parser.chapters,
    }


def fetch_url(
    url: str,
    cookie: str = "",
    proxy: str = "",
    timeout: int = 20,
) -> str:
    """Fetch HTML from a URL with optional Cookie and HTTP/HTTPS proxy."""
    headers = {
        "User-Agent": DEFAULT_USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7",
    }
    if cookie.strip():
        headers["Cookie"] = cookie.strip()

    req = urllib.request.Request(url, headers=headers)
    handlers: list[urllib.request.BaseHandler] = []
    if proxy.strip():
        handlers.append(
            urllib.request.ProxyHandler({"http": proxy.strip(), "https": proxy.strip()})
        )
    opener = urllib.request.build_opener(*handlers)

    try:
        with opener.open(req, timeout=timeout) as resp:
            charset = resp.headers.get_content_charset() or "utf-8"
            return resp.read().decode(charset, errors="replace")
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code} khi tải {url}: {exc.reason}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(
            f"Không thể kết nối tới {url} ({exc.reason}). "
            "Nếu mạng hiện tại chặn TLS tới domain này, hãy cấu hình Proxy hoặc dùng tab 'Parse từ HTML đã lưu'."
        ) from exc


def crawl_chapters(
    start_url: str,
    max_chapters: int = 10,
    cookie: str = "",
    proxy: str = "",
    delay_sec: float = 0.5,
) -> dict[str, Any]:
    """Crawl one or more sequential chapters starting from start_url."""
    max_chapters = max(1, min(max_chapters, 200))
    crawled: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    visited: set[str] = set()
    novel_title = ""
    chapter_list: list[dict[str, Any]] = []

    current_url = start_url.strip()
    for idx in range(max_chapters):
        if not current_url or current_url in visited:
            break
        visited.add(current_url)

        try:
            raw_html = fetch_url(current_url, cookie=cookie, proxy=proxy)
            parsed = parse_novelbiz_html(raw_html, source_url=current_url)
            if not novel_title and parsed["novel_title"]:
                novel_title = parsed["novel_title"]
            if not chapter_list and parsed["chapters"]:
                chapter_list = parsed["chapters"]
            crawled.append(parsed)
            current_url = parsed.get("next_url", "")
        except Exception as exc:
            errors.append({"url": current_url, "error": str(exc)})
            break

        if current_url and idx + 1 < max_chapters and delay_sec > 0:
            time.sleep(delay_sec)

    return {
        "novel_title": novel_title or "Truyện Novelbiz",
        "crawled": crawled,
        "errors": errors,
        "chapter_list": chapter_list,
    }


def export_txt(novel_title: str, chapters: list[dict[str, Any]]) -> str:
    """Render crawled chapters into a clean plain-text document."""
    lines = [novel_title.upper(), "=" * max(20, len(novel_title)), ""]
    for ch in chapters:
        lines.append(ch.get("chapter_title", "Không rõ tiêu đề"))
        lines.append("-" * 40)
        if ch.get("is_locked"):
            lines.append(f"[CHƯƠNG BỊ KHÓA] {ch.get('lock_message', '')}".strip())
        elif ch.get("content"):
            lines.append(ch["content"])
        else:
            lines.append("[Không có nội dung]")
        lines.extend(["", ""])
    return "\n".join(lines).strip() + "\n"


def export_html(novel_title: str, chapters: list[dict[str, Any]]) -> str:
    """Render crawled chapters into a standalone readable HTML document."""
    sections: list[str] = []
    for ch in chapters:
        title = html.escape(ch.get("chapter_title", "Không rõ tiêu đề"))
        if ch.get("is_locked"):
            msg = html.escape(ch.get("lock_message", "Chương này đang bị khóa."))
            body = f'<p class="locked">[CHƯƠNG BỊ KHÓA] {msg}</p>'
        else:
            paras = ch.get("paragraphs") or []
            if not paras and ch.get("content"):
                paras = [p for p in ch["content"].split("\n\n") if p.strip()]
            body = "\n".join(f"<p>{html.escape(p)}</p>" for p in paras) or "<p>[Không có nội dung]</p>"
        sections.append(f"<section class=\"chapter\"><h2>{title}</h2>{body}</section>")

    escaped_title = html.escape(novel_title)
    joined_sections = "\n".join(sections)
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escaped_title}</title>
  <style>
    body {{ font-family: Georgia, 'Times New Roman', serif; max-width: 760px; margin: 40px auto; padding: 0 20px; line-height: 1.8; color: #1f2937; background: #faf8f5; }}
    h1 {{ text-align: center; margin-bottom: 2rem; }}
    .chapter {{ margin-bottom: 3rem; padding-bottom: 2rem; border-bottom: 1px solid #e5e7eb; }}
    .chapter h2 {{ font-size: 1.35rem; color: #111827; margin-bottom: 1rem; }}
    p {{ margin: 0 0 1rem; text-align: justify; }}
    .locked {{ color: #b91c1c; font-style: italic; }}
  </style>
</head>
<body>
  <h1>{escaped_title}</h1>
  {joined_sections}
</body>
</html>
"""
