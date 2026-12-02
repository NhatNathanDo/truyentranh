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

  const total = indexData.total_chapters;
  const hasPrev = chapter.index > 0;
  const hasNext = chapter.index < total - 1;

  useEffect(() => {
    saveNovelProgress(slug, chapter.index, chapter.title_vi);
    window.scrollTo({ top: 0, behavior: "instant" as ScrollBehavior });
  }, [slug, chapter.index, chapter.title_vi]);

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
      <header className="topbar">
        <div style={{ display: "flex", alignItems: "center", gap: 8, minWidth: 0 }}>
          <Link href={`/novel/${slug}`} className="btn">
            ←
          </Link>
          <button type="button" className="btn" onClick={() => setDrawerOpen(true)}>
            ☰ Mục lục
          </button>
          <span className="brand-title">{indexData.title_vi}</span>
        </div>
        <ThemeControls showFontControls onPrefsChange={setPrefs} />
      </header>

      <main className="container">
        <article className="card reader-card">
          <div style={{ borderBottom: "1px solid var(--border)", paddingBottom: 14 }}>
            <h1 style={{ margin: "0 0 6px", fontSize: "1.35rem", lineHeight: 1.4 }}>
              {chapter.title_vi}
            </h1>
            <div className="muted" style={{ fontSize: "0.84rem" }}>
              {chapter.word_count} từ · Phần {chapter.index + 1}/{total}
            </div>
          </div>

          <div
            className={`ch-body ${prefs.sans ? "sans" : ""}`}
            style={{ fontSize: `${prefs.fontSize}px` }}
          >
            {chapter.paragraphs.map((p, idx) => (
              <p key={idx}>{p}</p>
            ))}
          </div>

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
                style={{
                  width: "100%",
                  padding: "8px 10px",
                  borderRadius: 8,
                  border: "1px solid var(--border)",
                  background: "var(--bg)",
                  color: "var(--text)",
                }}
              />
            </div>
            <div style={{ flex: 1, overflowY: "auto", padding: 8, display: "flex", flexDirection: "column", gap: 4 }}>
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
