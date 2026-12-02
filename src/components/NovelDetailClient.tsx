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
  const chapters = indexData.chapters.filter((ch) => {
    const q = search.trim().toLowerCase();
    return !q || ch.title_vi.toLowerCase().includes(q);
  });

  return (
    <>
      <header className="topbar">
        <div style={{ display: "flex", alignItems: "center", gap: 10, minWidth: 0 }}>
          <Link href="/" className="btn">
            ← Tủ truyện
          </Link>
          <span className="brand-title">{novel.title}</span>
        </div>
        <ThemeControls />
      </header>

      <main className="container">
        <section className="card">
          <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 8 }}>
            <span className="badge">{novel.genre}</span>
            <span className="muted">
              {novel.status} · {indexData.total_chapters} phần
            </span>
          </div>
          <h1 style={{ margin: "10px 0 6px", fontSize: "1.6rem", color: "var(--accent)" }}>
            {novel.title}
          </h1>
          <div className="muted" style={{ marginBottom: 12 }}>
            Tác giả: {novel.author}
          </div>
          <p style={{ margin: "0 0 16px" }}>{novel.description}</p>

          <div style={{ display: "flex", flexWrap: "wrap", gap: 10 }}>
            <Link href={`/novel/${novel.slug}/0`} className="btn btn-primary">
              Đọc từ đầu
            </Link>
            {progress && (
              <Link href={`/novel/${novel.slug}/${progress.lastChapter}`} className="btn">
                Đọc tiếp: {progress.lastTitle}
              </Link>
            )}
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
              Mục lục ({indexData.total_chapters} phần)
            </h2>
            <input
              type="search"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Tìm chương..."
              style={{
                padding: "8px 12px",
                borderRadius: 8,
                border: "1px solid var(--border)",
                background: "var(--bg)",
                color: "var(--text)",
                minWidth: 220,
              }}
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
