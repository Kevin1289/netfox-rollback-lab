const W = 560, H = 200, M = { l: 36, r: 12, t: 12, b: 26 };

export default function DivergenceChart({ series }) {
  const all = series.flatMap((s) => s.data || []);
  if (!all.length) return null;
  const n = Math.max(...series.map((s) => (s.data || []).length));
  const ymax = Math.max(1, ...all);
  const px = (i) => M.l + (i / (n - 1)) * (W - M.l - M.r);
  const py = (v) => M.t + (1 - v / ymax) * (H - M.t - M.b);

  return (
    <div className="chart">
      <svg viewBox={`0 0 ${W} ${H}`} width="100%" role="img" aria-label="divergence over time">
        {[0, 0.5, 1].map((f, i) => {
          const y = py(f * ymax);
          return (
            <g key={i}>
              <line x1={M.l} y1={y} x2={W - M.r} y2={y} stroke="#2d333b" />
              <text x={M.l - 6} y={y + 3} fill="#8b949e" fontSize="10" textAnchor="end">{Math.round(f * ymax)}</text>
            </g>
          );
        })}
        {series.map((s) => (
          <polyline key={s.label} fill="none" stroke={s.color} strokeWidth="2"
            points={(s.data || []).map((v, i) => `${px(i)},${py(v)}`).join(" ")} />
        ))}
        <text x={M.l} y={H - 4} fill="#8b949e" fontSize="10">tick → · client-vs-server divergence</text>
      </svg>
      <div className="legend">
        {series.map((s) => <span key={s.label}><i style={{ background: s.color }} />{s.label}</span>)}
      </div>
    </div>
  );
}
