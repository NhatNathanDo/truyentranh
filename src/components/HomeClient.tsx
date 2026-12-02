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
        <span className="brand-title">Tủ Truyện Ngôn Tình</span>
        <ThemeControls />
      </header>

      <main className="container">
        <div className="card" style={{ marginBottom: 18 }}>
          <h1 style={{ margin: "0 0 6px", fontSize: "1.45rem", color: "var(--accent)" }}>
            Thư viện truyện chữ
          </h1>
          <p className="muted" style={{ margin: "0 0 12px" }}>
            Cái này chưa search được đâu tại cũng có 1 truyện à bé iu Quỳnh Anh của anh
          </p>
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Tìm tên truyện, tác giả..."
            style={{
              width: "100%",
              padding: "10px 12px",
              borderRadius: 10,
              border: "1px solid var(--border)",
              background: "var(--bg)",
              color: "var(--text)",
              fontSize: "0.95rem",
            }}
          />
        </div>

        <div className="novel-grid">
          {filtered.map((novel) => {
            const prog = progressMap[novel.slug];
            return (
              <article key={novel.slug} className="card novel-card">
                <div style={{ display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: 8 }}>
                  <span className="badge">{novel.genre}</span>
                  <span className="muted">
                    {novel.status} · {novel.totalChapters} phần
                  </span>
                </div>

                <Link href={`/novel/${novel.slug}`}>
                  <h2 className="novel-title">{novel.title}</h2>
                </Link>
                <div className="muted">Tác giả: {novel.author}</div>
                <p style={{ margin: "4px 0 8px", fontSize: "0.95rem" }}>{novel.description}</p>

                <div style={{ display: "flex", flexWrap: "wrap", gap: 10, marginTop: 4 }}>
                  {prog ? (
                    <Link
                      href={`/novel/${novel.slug}/${prog.lastChapter}`}
                      className="btn btn-primary"
                    >
                      Đọc tiếp: {prog.lastTitle}
                    </Link>
                  ) : (
                    <Link href={`/novel/${novel.slug}/0`} className="btn btn-primary">
                      Đọc từ đầu
                    </Link>
                  )}
                  <Link href={`/novel/${novel.slug}`} className="btn">
                    Mục lục ({novel.totalChapters})
                  </Link>
                </div>
              </article>
            );
          })}
        </div>
      </main>
    </>
  );
}
