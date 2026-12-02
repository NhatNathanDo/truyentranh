import html
import re
import urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8", errors="replace")

index_html = fetch("https://www.52shuku.net/yanqing/b/bjQij.html")
print("=== INDEX HTML LEN:", len(index_html))
t = re.search(r"<title>(.*?)</title>", index_html, re.S | re.I)
print("Title:", html.unescape(t.group(1)).strip() if t else None)

h1 = re.search(r"<h1[^>]*>(.*?)</h1>", index_html, re.S | re.I)
print("H1:", re.sub(r"<[^>]+>", "", h1.group(1)).strip() if h1 else None)

links = re.findall(r'<a[^>]+href=["\']([^"\']*bjQij[^"\']*)["\'][^>]*>(.*?)</a>', index_html, re.S | re.I)
print(f"Found {len(links)} bjQij links on index page:")
for href, text in links[:15]:
    print(" ", href, "|", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", text)).strip())
if len(links) > 15:
    print("  ...")
    for href, text in links[-5:]:
        print(" ", href, "|", re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", text)).strip())

ch1_html = fetch("https://www.52shuku.net/yanqing/b/bjQij_2.html")
print("\n=== CH1 HTML LEN:", len(ch1_html))
for cls in ["article-content", "book_con", "content", "nr_nr", "chapter", "title", "page"]:
    for m in re.finditer(rf'<(div|article|h1|h2|ul)[^>]*class=["\']([^"\']*{cls}[^"\']*)["\'][^>]*>', ch1_html, re.I):
        print(f"Tag {m.group(1)} class={m.group(2)!r}")

m_art = re.search(r'<article[^>]*class=["\'][^"\']*article-content[^"\']*["\'][^>]*>(.*?)</article>', ch1_html, re.S | re.I)
if not m_art:
    m_art = re.search(r'<div[^>]*class=["\'][^"\']*(?:article-content|book_con|content)[^"\']*["\'][^>]*>(.*?)</div>', ch1_html, re.S | re.I)
if m_art:
    print("\n--- Content sample (first 800 chars) ---")
    print(m_art.group(1)[:800])
    print("\n--- Content sample (last 500 chars) ---")
    print(m_art.group(1)[-500:])
