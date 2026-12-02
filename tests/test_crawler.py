import json
import threading
import unittest
import urllib.request

from crawler import export_html, export_txt, parse_novelbiz_html
from server import create_server


LOCKED_HTML = """<!DOCTYPE html>
<html>
<head><title>Gửi Em Một Bức Thư Tình - Chương 21</title></head>
<body>
  <a href="https://novelbiz.art/gui-em-mot-buc-thu-tinh-ly-mo-tich" class="content-title-a">
    <span class="watch-nav-title content-title crop-text-1">Gửi Em Một Bức Thư Tình</span>
  </a>
  <h1 class="watch-chapter-title">Chương 21: Môi răng quyện chặt, hơi nóng tăng cao</h1>
  <div class="watch-chapter-detail chapter-c" id="chapter-c">
    <img src="img_log_new.png" alt="" />
    <div class="mask"></div>
    <div class="box-lock">
      <div class="lock-icon">
        <div class="lock-text">
          <span>Bạn sẽ mất 55 Cúp <br> để mở khóa ĐỌC FULL CẢ BỘ TRUYỆN</span>
        </div>
      </div>
      <div class="unlocked-content"><button class="btn btn-unlock">Mở khóa luôn</button></div>
    </div>
  </div>
  <a href="https://novelbiz.art/gui-em-mot-buc-thu-tinh-ly-mo-tich/chuong-20/" rel="nofollow">
    <span class="page-text">Chương trước</span>
  </a>
  <a href="https://novelbiz.art/gui-em-mot-buc-thu-tinh-ly-mo-tich/chuong-22/" rel="nofollow">
    <span class="page-text">Chương sau</span>
  </a>
  <div id="watch-main" class="watch-chapter-list watch-chapter-list-pc">
    <a href="https://novelbiz.art/gui-em-mot-buc-thu-tinh-ly-mo-tich/chuong-1/">
      <div class="chapter-list-item">
        <span class="chapter-item-title chapter-item-title-text">Chương 1: Mở đầu</span>
        <span class="iconfont episode-icon lock-icon" style="display:none"></span>
      </div>
    </a>
    <a href="https://novelbiz.art/gui-em-mot-buc-thu-tinh-ly-mo-tich/chuong-21/">
      <div class="chapter-list-item">
        <span class="chapter-item-title chapter-item-title-text">Chương 21: Môi răng quyện chặt</span>
        <span class="iconfont episode-icon lock-icon" style="display:inline"></span>
      </div>
    </a>
  </div>
</body>
</html>
"""

UNLOCKED_HTML = """<!DOCTYPE html>
<html>
<head><title>Gửi Em Một Bức Thư Tình - Chương 1</title></head>
<body>
  <a href="https://novelbiz.art/gui-em-mot-buc-thu-tinh-ly-mo-tich" class="content-title-a">
    <span class="watch-nav-title">Gửi Em Một Bức Thư Tình</span>
  </a>
  <h1 class="watch-chapter-title">Chương 1: Gặp lại Tưởng Úc Thành</h1>
  <div class="watch-chapter-detail chapter-c" id="chapter-c">
    <p>Đoạn văn thứ nhất rất dài.<br>Xuống dòng trong đoạn.</p>
    <script>console.log("ad");</script>
    <p>Đoạn văn thứ hai.</p>
  </div>
  <a href="/gui-em-mot-buc-thu-tinh-ly-mo-tich/chuong-2/">Chương sau</a>
</body>
</html>
"""


class TestNovelbizCrawler(unittest.TestCase):
    def test_parse_locked_chapter(self) -> None:
        res = parse_novelbiz_html(
            LOCKED_HTML,
            source_url="https://novelbiz.art/gui-em-mot-buc-thu-tinh-ly-mo-tich/chuong-21/",
        )
        self.assertEqual(res["novel_title"], "Gửi Em Một Bức Thư Tình")
        self.assertEqual(res["chapter_title"], "Chương 21: Môi răng quyện chặt, hơi nóng tăng cao")
        self.assertTrue(res["is_locked"])
        self.assertIn("55 Cúp", res["lock_message"])
        self.assertEqual(res["paragraphs"], [])
        self.assertEqual(
            res["prev_url"],
            "https://novelbiz.art/gui-em-mot-buc-thu-tinh-ly-mo-tich/chuong-20/",
        )
        self.assertEqual(
            res["next_url"],
            "https://novelbiz.art/gui-em-mot-buc-thu-tinh-ly-mo-tich/chuong-22/",
        )
        self.assertEqual(len(res["chapters"]), 2)
        self.assertFalse(res["chapters"][0]["locked"])
        self.assertTrue(res["chapters"][1]["locked"])

    def test_parse_unlocked_chapter_and_export(self) -> None:
        res = parse_novelbiz_html(
            UNLOCKED_HTML,
            source_url="https://novelbiz.art/gui-em-mot-buc-thu-tinh-ly-mo-tich/chuong-1/",
        )
        self.assertFalse(res["is_locked"])
        self.assertEqual(
            res["paragraphs"],
            ["Đoạn văn thứ nhất rất dài.\nXuống dòng trong đoạn.", "Đoạn văn thứ hai."],
        )
        self.assertEqual(
            res["next_url"],
            "https://novelbiz.art/gui-em-mot-buc-thu-tinh-ly-mo-tich/chuong-2/",
        )

        txt = export_txt(res["novel_title"], [res])
        self.assertIn("GỬI EM MỘT BỨC THƯ TÌNH", txt)
        self.assertIn("Đoạn văn thứ hai.", txt)

        html_doc = export_html(res["novel_title"], [res])
        self.assertIn("<h2>Chương 1: Gặp lại Tưởng Úc Thành</h2>", html_doc)
        self.assertIn("<p>Đoạn văn thứ hai.</p>", html_doc)

    def test_server_endpoints(self) -> None:
        srv = create_server(host="127.0.0.1", port=0)
        port = srv.server_address[1]
        thread = threading.Thread(target=srv.serve_forever, daemon=True)
        thread.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                body = resp.read().decode("utf-8")
                self.assertIn("Novelbiz Crawler", body)

            req = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/parse-html",
                data=json.dumps({"html": UNLOCKED_HTML, "url": "https://novelbiz.art/x/chuong-1/"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                payload = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(len(payload["crawled"]), 1)
                self.assertEqual(payload["crawled"][0]["chapter_title"], "Chương 1: Gặp lại Tưởng Úc Thành")
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
