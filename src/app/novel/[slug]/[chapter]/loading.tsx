export default function ChapterLoading() {
  return (
    <>
      <header className="topbar">
        <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
          <div className="skeleton" style={{ width: 38, height: 32, borderRadius: 12 }} />
          <div className="skeleton" style={{ width: 92, height: 32, borderRadius: 12 }} />
        </div>
        <div style={{ display: "flex", gap: 6 }}>
          <div className="skeleton" style={{ width: 38, height: 32, borderRadius: 12 }} />
          <div className="skeleton" style={{ width: 38, height: 32, borderRadius: 12 }} />
          <div className="skeleton" style={{ width: 54, height: 32, borderRadius: 12 }} />
          <div className="skeleton" style={{ width: 88, height: 32, borderRadius: 12 }} />
        </div>
      </header>
      <main className="container">
        <article className="card reader-card">
          <div className="skeleton" style={{ width: "78%", height: 28, marginBottom: 12 }} />
          <div style={{ display: "flex", gap: 10, marginBottom: 18 }}>
            <div className="skeleton" style={{ width: 72, height: 22, borderRadius: 999 }} />
            <div className="skeleton" style={{ width: 88, height: 22, borderRadius: 999 }} />
          </div>
          <div className="ornament-divider">❀</div>
          <div style={{ display: "flex", flexDirection: "column", gap: 14, marginTop: 20 }}>
            <div className="skeleton" style={{ width: "100%", height: 18 }} />
            <div className="skeleton" style={{ width: "94%", height: 18 }} />
            <div className="skeleton" style={{ width: "98%", height: 18 }} />
            <div className="skeleton" style={{ width: "86%", height: 18 }} />
            <div className="skeleton" style={{ width: "100%", height: 18, marginTop: 8 }} />
            <div className="skeleton" style={{ width: "92%", height: 18 }} />
            <div className="skeleton" style={{ width: "80%", height: 18 }} />
          </div>
        </article>
      </main>
    </>
  );
}
