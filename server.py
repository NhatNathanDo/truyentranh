"""Local HTTP server for the Novelbiz Crawler web application."""

from __future__ import annotations

import json
import re
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from crawler import crawl_chapters, export_html, export_txt, parse_novelbiz_html

ROOT_DIR = Path(__file__).resolve().parent
INDEX_FILE = ROOT_DIR / "static" / "index.html"


def _safe_filename(name: str, ext: str) -> str:
    cleaned = re.sub(r'[\\/:*?"<>|]+', "_", name).strip() or "novel"
    return f"{cleaned}.{ext}"


class CrawlerRequestHandler(BaseHTTPRequestHandler):
    """HTTP handler serving the UI and JSON/export APIs."""

    server_version = "NovelbizCrawler/1.0"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def _send_json(self, payload: Any, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_bytes(
        self,
        data: bytes,
        content_type: str,
        status: int = HTTPStatus.OK,
        filename: str | None = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        if filename:
            encoded = urllib.parse.quote(filename)
            self.send_header(
                "Content-Disposition",
                f"attachment; filename=\"novel.txt\"; filename*=UTF-8''{encoded}",
            )
        self.end_headers()
        self.wfile.write(data)

    def _read_json(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length <= 0:
            return {}
        if length > 25 * 1024 * 1024:
            raise ValueError("Payload vượt quá giới hạn 25MB.")
        raw = self.rfile.read(length).decode("utf-8", errors="replace")
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("JSON payload phải là object.")
        return data

    def do_GET(self) -> None:  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path in {"/", "/index.html"}:
            if not INDEX_FILE.exists():
                self._send_json({"error": "Missing index.html"}, HTTPStatus.NOT_FOUND)
                return
            self._send_bytes(
                INDEX_FILE.read_bytes(),
                "text/html; charset=utf-8",
            )
            return
        if parsed.path == "/api/health":
            self._send_json({"status": "ok"})
            return
        self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        try:
            data = self._read_json()
        except Exception as exc:
            self._send_json({"error": f"Dữ liệu không hợp lệ: {exc}"}, HTTPStatus.BAD_REQUEST)
            return

        if parsed.path == "/api/crawl":
            url = str(data.get("url", "")).strip()
            if not url.startswith(("http://", "https://")):
                self._send_json(
                    {"error": "URL phải bắt đầu bằng http:// hoặc https://"},
                    HTTPStatus.BAD_REQUEST,
                )
                return
            try:
                max_chapters = int(data.get("max_chapters", 5))
            except (TypeError, ValueError):
                max_chapters = 5
            try:
                delay_sec = float(data.get("delay_sec", 0.5))
            except (TypeError, ValueError):
                delay_sec = 0.5

            result = crawl_chapters(
                start_url=url,
                max_chapters=max_chapters,
                cookie=str(data.get("cookie", "")),
                proxy=str(data.get("proxy", "")),
                delay_sec=max(0.0, min(delay_sec, 10.0)),
            )
            self._send_json(result)
            return

        if parsed.path == "/api/parse-html":
            files = data.get("files")
            if isinstance(files, list) and files:
                crawled = []
                novel_title = ""
                chapter_list = []
                for item in files:
                    if not isinstance(item, dict):
                        continue
                    html_text = str(item.get("html", ""))
                    src_url = str(item.get("url", "") or item.get("name", ""))
                    if not html_text.strip():
                        continue
                    parsed_ch = parse_novelbiz_html(html_text, source_url=src_url)
                    if not novel_title and parsed_ch["novel_title"]:
                        novel_title = parsed_ch["novel_title"]
                    if not chapter_list and parsed_ch["chapters"]:
                        chapter_list = parsed_ch["chapters"]
                    crawled.append(parsed_ch)
                self._send_json({
                    "novel_title": novel_title or "Truyện Novelbiz",
                    "crawled": crawled,
                    "errors": [],
                    "chapter_list": chapter_list,
                })
                return

            html_text = str(data.get("html", ""))
            if not html_text.strip():
                self._send_json({"error": "Thiếu nội dung HTML."}, HTTPStatus.BAD_REQUEST)
                return
            src_url = str(data.get("url", ""))
            parsed_ch = parse_novelbiz_html(html_text, source_url=src_url)
            self._send_json({
                "novel_title": parsed_ch["novel_title"] or "Truyện Novelbiz",
                "crawled": [parsed_ch],
                "errors": [],
                "chapter_list": parsed_ch["chapters"],
            })
            return

        if parsed.path == "/api/export":
            fmt = str(data.get("format", "txt")).lower()
            novel_title = str(data.get("novel_title", "Truyện Novelbiz"))
            chapters = data.get("chapters")
            if not isinstance(chapters, list) or not chapters:
                self._send_json({"error": "Không có chương nào để xuất."}, HTTPStatus.BAD_REQUEST)
                return
            if fmt == "html":
                content = export_html(novel_title, chapters).encode("utf-8")
                self._send_bytes(
                    content,
                    "text/html; charset=utf-8",
                    filename=_safe_filename(novel_title, "html"),
                )
                return
            content = export_txt(novel_title, chapters).encode("utf-8")
            self._send_bytes(
                content,
                "text/plain; charset=utf-8",
                filename=_safe_filename(novel_title, "txt"),
            )
            return

        self._send_json({"error": "Not found"}, HTTPStatus.NOT_FOUND)


def create_server(host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    """Create and return the configured HTTP server."""
    return ThreadingHTTPServer((host, port), CrawlerRequestHandler)


if __name__ == "__main__":
    srv = create_server()
    print("Novelbiz Crawler đang chạy tại http://127.0.0.1:8765")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nĐã dừng server.")
        srv.server_close()
