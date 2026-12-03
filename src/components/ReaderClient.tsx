"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import type { ChapterContent, NovelIndex } from "@/lib/novels";
import { ReaderPrefs, saveNovelProgress } from "@/lib/progress";
import { ThemeControls } from "./ThemeControls";

export function ReaderClient({
  slug,
  indexData,
  chapter,
}: {
  slug: string;
  indexData: NovelIndex;
  chapter: ChapterContent;
}) {
  const router = useRouter();
  const [prefs, setPrefs] = useState<ReaderPrefs>({ theme: "sepia", fontSize: 19, sans: false });
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [search, setSearch] = useState("");
  const [scrollPct, setScrollPct] = useState(0);

  const total = indexData.total_chapters;
  const hasPrev = chapter.index > 0;
  const hasNext = chapter.index < total - 1;

  useEffect(() => {
    saveNovelProgress(slug, chapter.index, chapter.title_vi);
    window.scrollTo({ top: 0, behavior: "instant" as ScrollBehavior });
    setScrollPct(0);
  }, [slug, chapter.index, chapter.title_vi]);

  useEffect(() => {
    const onScroll = () => {
      const doc = document.documentElement;
      const max = doc.scrollHeight - doc.clientHeight;
      if (max <= 0) {
        setScrollPct(100);
      } else {
        setScrollPct(Math.min(100, Math.max(0, Math.round((window.scrollY / max) * 100))));
      }
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, [chapter.index]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.target as HTMLElement)?.tagName === "INPUT") return;
      if (e.key === "ArrowLeft" && hasPrev) {
        router.push(`/novel/${slug}/${chapter.index - 1}`);
      } else if (e.key === "ArrowRight" && hasNext) {
        router.push(`/novel/${slug}/${chapter.index + 1}`);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [router, slug, chapter.index, hasPrev, hasNext]);

  const filteredChapters = indexData.chapters.filter((ch) => {
    const q = search.trim().toLowerCase();
    return !q || ch.title_vi.toLowerCase().includes(q);
  });

  return (
    <>
      <div className="reader-progress-bar" style={{ width: `${scrollPct}%` }} />
      <header className="topbar">
        <div style={{ display: "flex", alignItems: "center", gap: 6, minWidth: 0 }}>
          <Link href="/" className="btn" title="Về trang chủ" aria-label="Về trang chủ">
            🏠
          </Link>
          <Link href={`/novel/${slug}`} className="btn" title="Trang truyện" aria-label="Trang truyện">
            ←
          </Link>
          <button type="button" className="btn" onClick={() => setDrawerOpen(true)}>
            ☰ Mục lục
          </button>
          <span className="brand-title brand-title-reader">💌 {indexData.title_vi}</span>
        </div>
        <ThemeControls showFontControls onPrefsChange={setPrefs} />
      </header>

      <main className="container">
        <article className="card reader-card">
          <div>
            <h1 style={{ margin: "0 0 8px", fontSize: "1.4rem", lineHeight: 1.4, color: "var(--accent)" }}>
              {chapter.title_vi}
            </h1>
            <div className="muted" style={{ fontSize: "0.84rem", display: "flex", gap: 10, flexWrap: "wrap" }}>
              <span className="badge">{chapter.word_count} từ</span>
              <span className="badge">Phần {chapter.index + 1}/{total}</span>
            </div>
          </div>

          <div className="ornament-divider">❀</div>

          <div
            className={`ch-body ${prefs.sans ? "sans" : ""}`}
            style={{ fontSize: `${prefs.fontSize}px` }}
          >
            {chapter.paragraphs.map((p, idx) => (
              <p key={idx}>{p}</p>
            ))}
          </div>

          <div className="ornament-divider" style={{ marginTop: 28 }}>❀</div>

          <nav className="nav-bar">
            {hasPrev ? (
              <Link href={`/novel/${slug}/${chapter.index - 1}`} className="btn">
                ← Chương trước
              </Link>
            ) : (
              <button type="button" className="btn" disabled>
                ← Chương trước
              </button>
            )}

            <button type="button" className="btn" onClick={() => setDrawerOpen(true)}>
              Mục lục
            </button>

            {hasNext ? (
              <Link href={`/novel/${slug}/${chapter.index + 1}`} className="btn btn-primary">
                Chương sau →
              </Link>
            ) : (
              <button type="button" className="btn" disabled>
                Hết truyện
              </button>
            )}
          </nav>
        </article>
      </main>

      {drawerOpen && (
        <>
          <div className="drawer-backdrop" onClick={() => setDrawerOpen(false)} />
          <aside className="drawer">
            <div
              style={{
                padding: "14px 16px",
                borderBottom: "1px solid var(--border)",
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <strong>Danh sách chương</strong>
              <button type="button" className="btn" onClick={() => setDrawerOpen(false)}>
                ✕
              </button>
            </div>
            <div style={{ padding: "10px 14px", borderBottom: "1px solid var(--border)" }}>
              <input
                type="search"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Tìm chương..."
                className="input-pill"
              />
            </div>
            <div className="drawer-list">
              {filteredChapters.map((ch) => (
                <Link
                  key={ch.index}
                  href={`/novel/${slug}/${ch.index}`}
                  onClick={() => setDrawerOpen(false)}
                  className={`chapter-link ${ch.index === chapter.index ? "current" : ""}`}
                >
                  <span style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                    {ch.title_vi}
                  </span>
                </Link>
              ))}
            </div>
          </aside>
        </>
      )}
    </>
  );
}
