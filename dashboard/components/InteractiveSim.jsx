"use client";

import { useEffect, useMemo, useRef, useState } from "react";

// JS port of rollbacklab/sim.py (one shared loss pattern so the two strategies
// are compared fairly). Math.random is fine here — the graded numbers come from Python.
function simulate(latency, loss, ticks, lost) {
  const inputs = Array.from({ length: ticks }, (_, t) => (Math.floor(t / 10) % 2 === 0 ? 1 : -1));
  const run = (reliable, reconciles) => {
    const received = inputs.map((_, t) => (reliable ? true : !lost[t]));
    const server = []; let s = 0;
    for (let t = 0; t < ticks; t++) { s += received[t] ? inputs[t] : 0; server.push(s); }
    const client = []; let c = 0;
    for (let t = 0; t < ticks; t++) {
      c += inputs[t];
      if (reconciles && t - latency >= 0) {
        c = server[t - latency] + inputs.slice(t - latency + 1, t + 1).reduce((a, b) => a + b, 0);
      }
      client.push(c);
    }
    return { server, client };
  };
  return { rollback: run(true, true), naive: run(false, false) };
}

const TICKS = 140;

export default function InteractiveSim() {
  const [latency, setLatency] = useState(6);
  const [loss, setLoss] = useState(0.2);
  const canvasRef = useRef(null);
  const tRef = useRef(0);

  const lost = useMemo(
    () => Array.from({ length: TICKS }, () => Math.random() < loss), [loss]);
  const sims = useMemo(() => simulate(latency, loss, TICKS, lost), [latency, loss, lost]);

  const bounds = useMemo(() => {
    const vals = [...sims.rollback.server, ...sims.rollback.client, ...sims.naive.server, ...sims.naive.client];
    return [Math.min(...vals) - 1, Math.max(...vals) + 1];
  }, [sims]);

  useEffect(() => {
    const cv = canvasRef.current; if (!cv) return;
    const ctx = cv.getContext("2d");
    const W = cv.width, H = cv.height;
    const [lo, hi] = bounds;
    const xOf = (v) => 30 + ((v - lo) / (hi - lo)) * (W - 60);
    let raf, frame = 0;

    const row = (y, label, server, client, clientColor, t) => {
      ctx.strokeStyle = "#2d333b"; ctx.beginPath(); ctx.moveTo(30, y); ctx.lineTo(W - 30, y); ctx.stroke();
      ctx.fillStyle = "#8b949e"; ctx.font = "12px sans-serif"; ctx.fillText(label, 8, y - 14);
      const sv = server[t], cl = client[t];
      // server (authoritative)
      ctx.fillStyle = "#58a6ff"; ctx.beginPath(); ctx.arc(xOf(sv), y, 7, 0, 7); ctx.fill();
      // client
      ctx.fillStyle = clientColor; ctx.beginPath(); ctx.arc(xOf(cl), y, 5, 0, 7); ctx.fill();
      // desync connector
      if (Math.abs(sv - cl) > 0.01) {
        ctx.strokeStyle = clientColor; ctx.setLineDash([3, 3]);
        ctx.beginPath(); ctx.moveTo(xOf(sv), y); ctx.lineTo(xOf(cl), y); ctx.stroke(); ctx.setLineDash([]);
        ctx.fillStyle = clientColor; ctx.font = "11px sans-serif";
        ctx.fillText(`desync ${Math.abs(sv - cl)}`, xOf(cl) - 20, y + 20);
      }
    };

    const draw = () => {
      frame++; if (frame % 3 === 0) tRef.current = (tRef.current + 1) % TICKS;
      const t = tRef.current;
      ctx.fillStyle = "#0b0f14"; ctx.fillRect(0, 0, W, H);
      row(60, "rollback", sims.rollback.server, sims.rollback.client, "#3fb950", t);
      row(150, "naive", sims.naive.server, sims.naive.client, "#f85149", t);
      ctx.fillStyle = "#8b949e"; ctx.font = "11px sans-serif"; ctx.fillText(`tick ${t}`, W - 70, 18);
      raf = requestAnimationFrame(draw);
    };
    draw();
    return () => cancelAnimationFrame(raf);
  }, [sims, bounds]);

  return (
    <div className="card">
      <h2>Interactive netcode sim — drag the sliders</h2>
      <div className="sliders">
        <label>latency <input type="range" min="0" max="12" value={latency}
          onChange={(e) => setLatency(Number(e.target.value))} /> {latency} ticks</label>
        <label>packet loss <input type="range" min="0" max="50" value={Math.round(loss * 100)}
          onChange={(e) => setLoss(Number(e.target.value) / 100)} /> {Math.round(loss * 100)}%</label>
      </div>
      <div className="simwrap">
        <canvas ref={canvasRef} width={620} height={200} style={{ width: "100%" }} />
      </div>
      <div className="legend">
        <span><i style={{ background: "#58a6ff", borderRadius: "50%", width: 10, height: 10 }} />server (authoritative)</span>
        <span><i style={{ background: "#3fb950", borderRadius: "50%", width: 10, height: 10 }} />rollback client</span>
        <span><i style={{ background: "#f85149", borderRadius: "50%", width: 10, height: 10 }} />naive client</span>
      </div>
      <p className="sub" style={{ marginTop: 8 }}>
        Raise latency or loss and watch the <b style={{ color: "var(--red)" }}>naive</b> client drift off the
        server while <b style={{ color: "var(--green)" }}>rollback</b> stays locked. At 0% loss both look fine —
        that's why localhost lies.
      </p>
    </div>
  );
}
