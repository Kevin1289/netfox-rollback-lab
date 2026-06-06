"use client";

import DivergenceChart from "./DivergenceChart";

export default function TaskDetail({ task }) {
  if (!task) return <div className="card muted">Select a scenario.</div>;
  const rollback = task.candidates.find((c) => c.strategy === "rollback");
  const naive = task.candidates.find((c) => c.strategy === "naive");
  const series = [
    rollback && { label: "rollback", color: "#3fb950", data: rollback.divergence },
    naive && { label: "naive", color: "#f85149", data: naive.divergence },
  ].filter(Boolean);

  return (
    <div className="card">
      <div style={{ display: "flex", gap: 8, alignItems: "center", marginBottom: 6 }}>
        <span className="pill cat">{task.category}</span>
        <span className="pill cat">{task.difficulty}</span>
        <span className="pill cat">latency {task.scenario.latency}</span>
        <span className="pill cat">loss {Math.round(task.scenario.loss * 100)}%</span>
      </div>
      <h2 style={{ marginTop: 0 }}>{task.id}</h2>
      <p style={{ marginTop: 0 }}>{task.prompt}</p>

      <DivergenceChart series={series} />

      {task.candidates.map((c) => (
        <div key={c.name} className={`verdict ${c.passed ? "pass" : "fail"}`} style={{ marginTop: 8 }}>
          <b>{c.strategy}</b> — {c.detail}
        </div>
      ))}
    </div>
  );
}
