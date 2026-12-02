export type ReaderTheme = "sepia" | "light" | "dark";

export interface NovelProgress {
  lastChapter: number;
  lastTitle: string;
  readChapters: number[];
  updatedAt: number;
}

export interface ReaderPrefs {
  theme: ReaderTheme;
  fontSize: number;
  sans: boolean;
}

const PROGRESS_KEY = "novel_reader_progress_v1";
const PREFS_KEY = "novel_reader_prefs_v1";

export function getAllProgress(): Record<string, NovelProgress> {
  if (typeof window === "undefined") return {};
  try {
    const raw = localStorage.getItem(PROGRESS_KEY);
    return raw ? (JSON.parse(raw) as Record<string, NovelProgress>) : {};
  } catch {
    return {};
  }
}

export function getNovelProgress(slug: string): NovelProgress | null {
  const all = getAllProgress();
  return all[slug] || null;
}

export function saveNovelProgress(slug: string, chapterIndex: number, chapterTitle: string): void {
  if (typeof window === "undefined") return;
  try {
    const all = getAllProgress();
    const prev = all[slug];
    const readSet = new Set<number>(prev?.readChapters || []);
    readSet.add(chapterIndex);
    all[slug] = {
      lastChapter: chapterIndex,
      lastTitle: chapterTitle,
      readChapters: Array.from(readSet).sort((a, b) => a - b),
      updatedAt: Date.now(),
    };
    localStorage.setItem(PROGRESS_KEY, JSON.stringify(all));
  } catch {
    // Ignore storage quota errors
  }
}

export function getReaderPrefs(): ReaderPrefs {
  if (typeof window === "undefined") {
    return { theme: "sepia", fontSize: 19, sans: false };
  }
  try {
    const raw = localStorage.getItem(PREFS_KEY);
    if (!raw) return { theme: "sepia", fontSize: 19, sans: false };
    const parsed = JSON.parse(raw) as Partial<ReaderPrefs>;
    return {
      theme: parsed.theme === "light" || parsed.theme === "dark" ? parsed.theme : "sepia",
      fontSize: typeof parsed.fontSize === "number" ? parsed.fontSize : 19,
      sans: Boolean(parsed.sans),
    };
  } catch {
    return { theme: "sepia", fontSize: 19, sans: false };
  }
}

export function saveReaderPrefs(prefs: ReaderPrefs): void {
  if (typeof window === "undefined") return;
  try {
    localStorage.setItem(PREFS_KEY, JSON.stringify(prefs));
    document.documentElement.setAttribute("data-theme", prefs.theme);
  } catch {
    // Ignore storage errors
  }
}
