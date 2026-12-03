export default function HomeLoading() {
  return (
    <>
      <header className="topbar">
        <span className="brand-title">💌 Tủ Truyện Ngôn Tình</span>
        <div className="skeleton" style={{ width: 96, height: 32, borderRadius: 12 }} />
      </header>
      <main className="container">
        <div className="card hero-card" style={{ marginBottom: 20 }}>
          <div className="skeleton" style={{ width: 100, height: 22, borderRadius: 999, marginBottom: 10 }} />
          <div className="skeleton" style={{ width: "55%", height: 28, marginBottom: 8 }} />
          <div className="skeleton" style={{ width: "75%", height: 18, marginBottom: 16 }} />
          <div className="skeleton" style={{ width: "100%", height: 40, borderRadius: 999 }} />
        </div>
        <div className="card" style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <div className="skeleton" style={{ width: 120, height: 22, borderRadius: 999 }} />
          <div className="skeleton" style={{ width: "60%", height: 26 }} />
          <div className="skeleton" style={{ width: "35%", height: 16 }} />
          <div className="skeleton" style={{ width: "100%", height: 54 }} />
          <div style={{ display: "flex", gap: 10 }}>
            <div className="skeleton" style={{ width: 140, height: 36, borderRadius: 12 }} />
            <div className="skeleton" style={{ width: 110, height: 36, borderRadius: 12 }} />
          </div>
        </div>
      </main>
    </>
  );
}
