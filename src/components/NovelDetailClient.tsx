"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import type { NovelIndex, NovelSummary } from "@/lib/novels";
import { getNovelProgress, NovelProgress } from "@/lib/progress";
import { ThemeControls } from "./ThemeControls";

export function NovelDetailClient({
  novel,
  indexData,
}: {
  novel: NovelSummary;
  indexData: NovelIndex;
}) {
  const [progress, setProgress] = useState<NovelProgress | null>(null);
  const [search, setSearch] = useState("");

  useEffect(() => {
    setProgress(getNovelProgress(novel.slug));
  }, [novel.slug]);

  const readSet = new Set(progress?.readChapters || []);
  const readCount = readSet.size;
  const pct = indexData.total_chapters > 0 ? Math.min(100, Math.round((readCount / indexData.total_chapters) * 100)) : 0;
  const chapters = indexData.chapters.filter((ch) => {
    const q = search.trim().toLowerCase();
    return !q || ch.title_vi.toLowerCase().includes(q);
  });

  return (
    <>
      <header className="topbar">
        <div style={{ display: "flex", alignItems: "center", gap: 10, minWidth: 0 }}>
          <Link href="/" className="btn" title="Về trang chủ">
            🏠 Trang chủ
          </Link>
          <span className="brand-title">💌 {novel.title}</span>
        </div>
        <ThemeControls />
      </header>

      <main className="container">
        <section className="card hero-card">
          <div className="novel-layout novel-layout-detail">
            <div className="novel-cover-wrap">
              {novel.cover ? (
                <img src={novel.cover} alt={novel.title} className="novel-cover" />
              ) : (
                <div style={{ display: "grid", placeItems: "center", height: "100%", fontSize: "2.5rem" }}>💌</div>
              )}
            </div>

            <div className="novel-info">
              <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 8 }}>
                <span className="badge">✨ {novel.genre}</span>
                <span className="muted" style={{ fontSize: "0.84rem" }}>
                  {novel.status} · {indexData.total_chapters} phần
                </span>
              </div>
              <h1 style={{ margin: "4px 0 2px", fontSize: "1.6rem", color: "var(--accent)", letterSpacing: "-0.01em" }}>
                {novel.title}
              </h1>
              <div className="muted" style={{ fontSize: "0.9rem" }}>
                Tác giả: <strong>{novel.author}</strong>
              </div>
              <p style={{ margin: "4px 0 8px", lineHeight: 1.65 }}>{novel.description}</p>

              {progress && (
                <div style={{ margin: "0 0 8px" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.8rem", marginBottom: 5 }} className="muted">
                    <span>Tiến độ đọc</span>
                    <span>
                      {readCount}/{indexData.total_chapters} phần ({pct}%)
                    </span>
                  </div>
                  <div className="progress-track">
                    <div className="progress-fill" style={{ width: `${pct}%` }} />
                  </div>
                </div>
              )}

              <div style={{ display: "flex", flexWrap: "wrap", gap: 10, minWidth: 0 }}>
                <Link href={`/novel/${novel.slug}/0`} className="btn btn-primary">
                  📖 Đọc từ đầu
                </Link>
                {progress && (
                  <Link href={`/novel/${novel.slug}/${progress.lastChapter}`} className="btn btn-truncate" title={`Đọc tiếp: ${progress.lastTitle}`}>
                    <span>Đọc tiếp: {progress.lastTitle}</span>
                  </Link>
                )}
              </div>
            </div>
          </div>
        </section>

        <section className="card" style={{ marginTop: 18 }}>
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              flexWrap: "wrap",
              gap: 10,
            }}
          >
            <h2 style={{ margin: 0, fontSize: "1.15rem" }}>
              📑 Mục lục ({indexData.total_chapters} phần)
            </h2>
            <input
              type="search"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Tìm chương..."
              className="input-pill"
              style={{ maxWidth: 260 }}
            />
          </div>

          <div className="chapter-grid">
            {chapters.map((ch) => {
              const isCurrent = progress?.lastChapter === ch.index;
              const isRead = readSet.has(ch.index);
              return (
                <Link
                  key={ch.index}
                  href={`/novel/${novel.slug}/${ch.index}`}
                  className={`chapter-link ${isCurrent ? "current" : isRead ? "read" : ""}`}
                >
                  <span style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
                    {ch.title_vi}
                  </span>
                  <span className="muted" style={{ fontSize: "0.75rem", flexShrink: 0 }}>
                    {isCurrent ? "Đang đọc" : isRead ? "✓" : `${ch.word_count} từ`}
                  </span>
                </Link>
              );
            })}
          </div>
        </section>
      </main>
    </>
  );
}
