"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { CheckCircle2, RefreshCw, Trophy } from "lucide-react";
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiFetch } from "@/services/api";

export default function HackathonEvaluationPage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadScorecard = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiFetch("/api/intelligence/evaluation");
      setData(res);
    } catch (e: any) {
      setError(e.message || "Failed to load evaluation scorecard.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadScorecard();
  }, [loadScorecard]);

  const dims = data?.dimensions || [];

  return (
    <div className="space-y-6">
      <div className="p-5 rounded-2xl bg-gradient-to-r from-amber-950/50 via-slate-900 to-blue-950/60 border border-amber-500/35 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="text-[11px] font-mono text-amber-300 uppercase tracking-wider">Live Engineering &amp; Judging Telemetry</div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2 mt-0.5">
            <Trophy className="w-5 h-5 text-amber-400" /> Internal Hackathon Evaluation Scorecard
          </h1>
          <p className="text-xs text-slate-300 mt-1">{data?.methodology}</p>
        </div>
        <div className="flex items-center gap-3">
          <div className="px-4 py-2 rounded-xl bg-slate-950 border border-slate-800 text-right">
            <div className="text-[10px] text-slate-400 uppercase">Overall Evaluation</div>
            <div className="text-2xl font-extrabold text-emerald-400">{data?.overall_score ?? 0} / 100</div>
          </div>
          <button onClick={loadScorecard} className="px-3.5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-xs font-bold text-white flex items-center gap-1.5">
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} /> Refresh
          </button>
        </div>
      </div>

      {error && <div className="p-4 rounded-xl bg-red-950/40 border border-red-500/40 text-xs text-red-200">{error}</div>}

      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2">
        <h2 className="text-sm font-bold text-white">8 Judging Dimensions — Live Metric Comparison</h2>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={dims} margin={{ top: 10, right: 16, left: 0, bottom: 20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
              <XAxis dataKey="area" stroke="#94a3b8" fontSize={11} angle={-15} textAnchor="end" height={50} />
              <YAxis domain={[0, 100]} stroke="#94a3b8" fontSize={11} />
              <Tooltip contentStyle={{ backgroundColor: "#0f172a", border: "1px solid #334155", fontSize: "12px" }} />
              <Bar dataKey="score" radius={[6, 6, 0, 0]}>
                {dims.map((d: any, idx: number) => (
                  <Cell key={idx} fill={d.score >= 85 ? "#10b981" : d.score >= 65 ? "#f59e0b" : "#ef4444"} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
        {dims.map((d: any) => (
          <div key={d.key} className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2">
            <div className="flex items-center justify-between">
              <div className="font-bold text-white text-sm flex items-center gap-2">
                <CheckCircle2 className={`w-4 h-4 ${d.score >= 85 ? "text-emerald-400" : "text-amber-400"}`} />
                {d.area}
              </div>
              <span className="font-mono text-base font-extrabold text-cyan-300">{d.score} / 100</span>
            </div>
            <div className="w-full h-2 rounded-full bg-slate-800 overflow-hidden">
              <div
                className={`h-full ${d.score >= 85 ? "bg-emerald-500" : d.score >= 65 ? "bg-amber-500" : "bg-red-500"}`}
                style={{ width: `${d.score}%` }}
              />
            </div>
            <p className="text-slate-300 leading-relaxed">{d.evidence}</p>
          </div>
        ))}
      </div>

      <div className="flex flex-wrap gap-3 text-xs">
        <Link href="/judge-mode" className="px-4 py-2 rounded-xl bg-violet-600 hover:bg-violet-500 text-white font-bold">
          Launch 13-Step Judge Mode -&gt;
        </Link>
        <Link href="/explainable-ai" className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-cyan-300 font-semibold">
          Inspect Explainable AI Center
        </Link>
        <Link href="/audit" className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 font-semibold">
          Inspect Immutable Audit Trail
        </Link>
      </div>
    </div>
  );
}
