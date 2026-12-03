"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import type { NovelSummary } from "@/lib/novels";
import { getAllProgress, NovelProgress } from "@/lib/progress";
import { ThemeControls } from "./ThemeControls";

export function HomeClient({ novels }: { novels: NovelSummary[] }) {
  const [progressMap, setProgressMap] = useState<Record<string, NovelProgress>>({});
  const [query, setQuery] = useState("");

  useEffect(() => {
    setProgressMap(getAllProgress());
  }, []);

  const filtered = novels.filter((n) => {
    const q = query.trim().toLowerCase();
    if (!q) return true;
    return (
      n.title.toLowerCase().includes(q) ||
      n.author.toLowerCase().includes(q) ||
      n.genre.toLowerCase().includes(q)
    );
  });

  return (
    <>
      <header className="topbar">
        <span className="brand-title">💌 Tủ Truyện của emteii.jpg</span>
        <ThemeControls />
      </header>

      <main className="container container-wide">
        <div className="card hero-card" style={{ marginBottom: 20 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 6 }}>
            <span className="badge">🌸 Góc đọc nhỏ</span>
          </div>
          <h1 style={{ margin: "0 0 6px", fontSize: "1.45rem", color: "var(--accent)" }}>
            Thư viện truyện chữ
          </h1>
          <p className="muted" style={{ margin: "0 0 14px" }}>
            Muốn đọc thêm bộ nào nói anh anh kéo cho nha bé Quỳnh Anh đáng iu
          </p>
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Tìm tên truyện, tác giả..."
            className="input-pill"
          />
        </div>

        <div className="novel-grid">
          {filtered.map((novel) => {
            const prog = progressMap[novel.slug];
            const readCount = prog?.readChapters?.length ?? 0;
            const pct = novel.totalChapters > 0 ? Math.min(100, Math.round((readCount / novel.totalChapters) * 100)) : 0;
            return (
              <article key={novel.slug} className="card novel-card">
                <div className="novel-layout">
                  <Link href={`/novel/${novel.slug}`} className="novel-cover-wrap" aria-label={novel.title}>
                    {novel.cover ? (
                      <img src={novel.cover} alt={novel.title} className="novel-cover" />
                    ) : (
                      <div style={{ display: "grid", placeItems: "center", height: "100%", fontSize: "2rem" }}>💌</div>
                    )}
                  </Link>

                  <div className="novel-info">
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 6, minWidth: 0 }}>
                      <span className="badge badge-truncate" style={{ fontSize: "0.72rem" }}>✨ {novel.genre}</span>
                      <span className="muted" style={{ fontSize: "0.78rem", flexShrink: 0 }}>
                        {novel.totalChapters} phần
                      </span>
                    </div>

                    <Link href={`/novel/${novel.slug}`}>
                      <h2 className="novel-title" style={{ fontSize: "1.15rem", lineHeight: 1.35 }}>{novel.title}</h2>
                    </Link>
                    <div className="muted" style={{ fontSize: "0.84rem" }}>
                      Tác giả: <strong>{novel.author}</strong> · {novel.status}
                    </div>
                    <p className="novel-desc">{novel.description}</p>

                    {prog && (
                      <div style={{ margin: "2px 0 6px" }}>
                        <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.78rem", marginBottom: 5 }} className="muted">
                          <span>Tiến độ đọc</span>
                          <span>
                            {readCount}/{novel.totalChapters} phần ({pct}%)
                          </span>
                        </div>
                        <div className="progress-track">
                          <div className="progress-fill" style={{ width: `${pct}%` }} />
                        </div>
                      </div>
                    )}

                    <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: "auto", paddingTop: 4, minWidth: 0 }}>
                      {prog ? (
                        <Link
                          href={`/novel/${novel.slug}/${prog.lastChapter}`}
                          className="btn btn-primary btn-truncate"
                          title={`Đọc tiếp: ${prog.lastTitle}`}
                        >
                          <span>📖 Đọc tiếp: {prog.lastTitle}</span>
                        </Link>
                      ) : (
                        <Link href={`/novel/${novel.slug}/0`} className="btn btn-primary">
                          📖 Đọc từ đầu
                        </Link>
                      )}
                      <Link href={`/novel/${novel.slug}`} className="btn">
                        Mục lục
                      </Link>
                    </div>
                  </div>
                </div>
              </article>
            );
          })}
        </div>
      </main>
    </>
  );
}
