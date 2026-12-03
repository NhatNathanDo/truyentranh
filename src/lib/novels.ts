import fs from "node:fs";
import path from "node:path";

export interface NovelSummary {
  slug: string;
  title: string;
  title_zh?: string;
  author: string;
  genre: string;
  status: string;
  totalChapters: number;
  description: string;
  cover?: string;
}

export interface ChapterMeta {
  index: number;
  title_vi: string;
  title_zh?: string;
  word_count: number;
}

export interface NovelIndex {
  title_vi: string;
  title_zh?: string;
  author_vi: string;
  total_chapters: number;
  chapters: ChapterMeta[];
}

export interface ChapterContent {
  index: number;
  title_vi: string;
  title_zh?: string;
  paragraphs: string[];
  word_count: number;
}

const DATA_DIR = path.join(process.cwd(), "public", "data");

export function getAllNovels(): NovelSummary[] {
  const filePath = path.join(DATA_DIR, "novels.json");
  if (!fs.existsSync(filePath)) return [];
  return JSON.parse(fs.readFileSync(filePath, "utf-8")) as NovelSummary[];
}

export function getNovelIndex(slug: string): NovelIndex | null {
  const filePath = path.join(DATA_DIR, "novels", slug, "index.json");
  if (!fs.existsSync(filePath)) return null;
  return JSON.parse(fs.readFileSync(filePath, "utf-8")) as NovelIndex;
}

export function getChapterContent(slug: string, chapterIndex: number): ChapterContent | null {
  const filePath = path.join(DATA_DIR, "novels", slug, "chapters", `${chapterIndex}.json`);
  if (!fs.existsSync(filePath)) return null;
  return JSON.parse(fs.readFileSync(filePath, "utf-8")) as ChapterContent;
}
