"use client";

import { useEffect, useState } from "react";
import dynamic from "next/dynamic";
import Leaderboard from "../components/Leaderboard";
import FailureTaxonomy from "../components/FailureTaxonomy";
import TaskDetail from "../components/TaskDetail";

const InteractiveSim = dynamic(() => import("../components/InteractiveSim"), { ssr: false });

export default function Page() {
  const [data, setData] = useState(null);
  const [selected, setSelected] = useState(null);
  const [err, setErr] = useState(null);

  useEffect(() => {
    fetch("results.json").then((r) => r.json()).then((d) => {
      setData(d);
      setSelected(d.tasks?.[0]?.id ?? null);
    }).catch((e) => setErr(String(e)));
  }, []);

  if (err) return <div className="wrap"><p className="muted">Could not load results.json — run <code>make run</code>. ({err})</p></div>;
  if (!data) return <div className="wrap"><p className="muted">Loading…</p></div>;
  const task = data.tasks.find((t) => t.id === selected);

  return (
    <div className="wrap">
      <header className="hero">
        <h1>netfox-rollback-lab</h1>
        <p>Rollback vs naive netcode under latency + packet loss — proof that localhost-only netcode desyncs when the network is real.</p>
        <div className="badges">
          <span className="badge">suite: {data.suite}</span>
          <span className="badge">mode: {data.mode}</span>
          <span className="badge">{data.tasks.length} scenarios</span>
          <span className="badge">categories: {data.categories.join(", ")}</span>
        </div>
      </header>

      <div className="grid"><Leaderboard leaderboard={data.leaderboard} categories={data.categories} /></div>
      <div className="grid"><InteractiveSim /></div>
      <div className="grid"><FailureTaxonomy taxonomy={data.failure_taxonomy} /></div>

      <h2 style={{ marginTop: 28, marginBottom: 10 }}>Scenarios</h2>
      <div className="grid" style={{ gridTemplateColumns: "minmax(220px, 1fr) 2fr", alignItems: "start" }}>
        <div className="tasklist">
          {data.tasks.map((t) => {
            const rb = t.candidates.find((c) => c.strategy === "rollback");
            return (
              <div key={t.id} className={`taskrow ${t.id === selected ? "active" : ""}`} onClick={() => setSelected(t.id)}>
                <span className={`pill ${rb?.passed ? "pass" : "fail"}`}>{rb?.passed ? "✓" : "✗"}</span>
                <span className="title">{t.id}<small>{t.category} · lat {t.scenario.latency} / loss {Math.round(t.scenario.loss * 100)}%</small></span>
              </div>
            );
          })}
        </div>
        <TaskDetail task={task} />
      </div>
      <p className="sub" style={{ marginTop: 32 }}>Built by <code>rollbacklab run</code>. Code MIT · data CC BY 4.0.</p>
    </div>
  );
}
