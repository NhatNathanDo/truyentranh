export default function NovelDetailLoading() {
  return (
    <>
      <header className="topbar">
        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          <div className="skeleton" style={{ width: 92, height: 32, borderRadius: 12 }} />
          <div className="skeleton" style={{ width: 160, height: 20 }} />
        </div>
        <div className="skeleton" style={{ width: 96, height: 32, borderRadius: 12 }} />
      </header>
      <main className="container">
        <section className="card hero-card" style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <div className="skeleton" style={{ width: 120, height: 22, borderRadius: 999 }} />
          <div className="skeleton" style={{ width: "62%", height: 30 }} />
          <div className="skeleton" style={{ width: "32%", height: 16 }} />
          <div className="skeleton" style={{ width: "100%", height: 56 }} />
          <div style={{ display: "flex", gap: 10 }}>
            <div className="skeleton" style={{ width: 130, height: 36, borderRadius: 12 }} />
            <div className="skeleton" style={{ width: 160, height: 36, borderRadius: 12 }} />
          </div>
        </section>
        <section className="card" style={{ marginTop: 18 }}>
          <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 16 }}>
            <div className="skeleton" style={{ width: 160, height: 24 }} />
            <div className="skeleton" style={{ width: 180, height: 36, borderRadius: 999 }} />
          </div>
          <div className="chapter-grid">
            {Array.from({ length: 12 }).map((_, i) => (
              <div key={i} className="skeleton" style={{ height: 42, borderRadius: 13 }} />
            ))}
          </div>
        </section>
      </main>
    </>
  );
}
