"use client";

import { useEffect, useState } from "react";
import { getReaderPrefs, ReaderPrefs, ReaderTheme, saveReaderPrefs } from "@/lib/progress";

const THEMES: { id: ReaderTheme; label: string }[] = [
  { id: "sepia", label: "📜 Giấy ấm" },
  { id: "light", label: "☀️ Sáng" },
  { id: "dark", label: "🌙 Ban đêm" },
];

export function ThemeControls({
  showFontControls = false,
  onPrefsChange,
}: {
  showFontControls?: boolean;
  onPrefsChange?: (prefs: ReaderPrefs) => void;
}) {
  const [prefs, setPrefs] = useState<ReaderPrefs>({ theme: "sepia", fontSize: 19, sans: false });

  useEffect(() => {
    const loaded = getReaderPrefs();
    setPrefs(loaded);
    document.documentElement.setAttribute("data-theme", loaded.theme);
    onPrefsChange?.(loaded);
  }, []);

  const update = (next: ReaderPrefs) => {
    setPrefs(next);
    saveReaderPrefs(next);
    onPrefsChange?.(next);
  };

  const cycleTheme = () => {
    const idx = THEMES.findIndex((t) => t.id === prefs.theme);
    const nextTheme = THEMES[(idx + 1) % THEMES.length].id;
    update({ ...prefs, theme: nextTheme });
  };

  const themeLabel = THEMES.find((t) => t.id === prefs.theme)?.label || "Giấy ấm";

  return (
    <div className="controls">
      {showFontControls && (
        <>
          <button
            type="button"
            className="btn"
            onClick={() => update({ ...prefs, fontSize: Math.max(14, prefs.fontSize - 1) })}
            title="Giảm cỡ chữ"
          >
            A-
          </button>
          <button
            type="button"
            className="btn"
            onClick={() => update({ ...prefs, fontSize: Math.min(28, prefs.fontSize + 1) })}
            title="Tăng cỡ chữ"
          >
            A+
          </button>
          <button
            type="button"
            className="btn"
            onClick={() => update({ ...prefs, sans: !prefs.sans })}
            title="Đổi kiểu chữ"
          >
            {prefs.sans ? "Sans" : "Serif"}
          </button>
        </>
      )}
      <button type="button" className="btn" onClick={cycleTheme} title="Đổi nền đọc">
        {themeLabel}
      </button>
    </div>
  );
}
