"use client";

import React, { useCallback, useEffect, useState } from "react";
import { AlertTriangle, HeartPulse, RefreshCw, ShieldAlert, Sliders } from "lucide-react";
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiFetch } from "@/services/api";

export default function HealthAndEarlyWarningsPage() {
  const [health, setHealth] = useState<any>(null);
  const [warnings, setWarnings] = useState<any>(null);
  const [weights, setWeights] = useState<Record<string, number>>({});
  const [sevFilter, setSevFilter] = useState<string>("all");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [h, w] = await Promise.all([
        apiFetch("/api/intelligence/health-score"),
        apiFetch("/api/intelligence/early-warnings"),
      ]);
      setHealth(h);
      setWarnings(w);
      if (h?.weights) setWeights(h.weights);
    } catch (e: any) {
      setError(e.message || "Failed to load health and warning telemetry.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const handleRecalculate = async () => {
    setSaving(true);
    try {
      const res = await apiFetch("/api/intelligence/health-score/recalculate", {
        method: "POST",
        body: JSON.stringify({ weights }),
      });
      setHealth(res);
      if (res?.weights) setWeights(res.weights);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setSaving(false);
    }
  };

  const filteredWarnings = (warnings?.warnings || []).filter(
    (w: any) => sevFilter === "all" || w.severity === sevFilter
  );

  const overall = health?.overall_score ?? 100;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <HeartPulse className="w-5 h-5 text-emerald-400" /> Festival Health Score &amp; Early Warning System
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            {health?.methodology || "Deterministic weighted composite across 8 documented operational indicators (zero AI-invented scores)."}
          </p>
        </div>
        <button onClick={loadAll} className="px-3.5 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-xs font-bold text-white flex items-center gap-1.5">
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} /> Refresh
        </button>
      </div>

      {error && <div className="p-4 rounded-xl bg-red-950/40 border border-red-500/40 text-xs text-red-200">{error}</div>}

      {/* Overall Score & History Chart */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="p-5 rounded-2xl bg-slate-900/80 border border-slate-800 flex flex-col justify-between space-y-3">
          <div>
            <div className="text-xs uppercase font-mono text-slate-400">Overall Festival Health Score</div>
            <div className={`text-5xl font-extrabold mt-2 ${overall >= 85 ? "text-emerald-400" : overall >= 65 ? "text-amber-400" : "text-red-400"}`}>
              {overall} <span className="text-lg text-slate-500">/ 100</span>
            </div>
            <div className="text-xs text-slate-300 mt-1">
              Status: <strong className="uppercase">{health?.status || "healthy"}</strong> • Delta vs prior:{" "}
              <span className="font-mono">{(health?.delta_from_previous ?? 0) >= 0 ? "+" : ""}{health?.delta_from_previous ?? 0}</span>
            </div>
          </div>
          <div className="space-y-1.5 text-xs pt-2 border-t border-slate-800">
            <div className="font-bold text-slate-300">Main Reasons for Current Score:</div>
            {(health?.change_reasons || []).slice(0, 4).map((r: string, i: number) => (
              <div key={i} className="text-[11px] text-slate-400">• {r}</div>
            ))}
          </div>
        </div>

        <div className="lg:col-span-2 p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2">
          <div className="flex items-center justify-between text-xs">
            <h2 className="text-sm font-bold text-white">Health Score Snapshot History</h2>
            <span className="text-slate-400">{health?.history?.length || 0} recorded snapshot(s)</span>
          </div>
          <div className="h-48">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={health?.history || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="trigger" stroke="#94a3b8" fontSize={10} />
                <YAxis domain={[0, 100]} stroke="#94a3b8" fontSize={10} />
                <Tooltip contentStyle={{ backgroundColor: "#0f172a", border: "1px solid #334155", fontSize: "12px" }} />
                <Line type="monotone" dataKey="overall_score" stroke="#10b981" strokeWidth={2.5} dot={{ r: 3 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* 8 Configurable Category Indicators */}
      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-sm font-bold text-white flex items-center gap-2">
            <Sliders className="w-4 h-4 text-cyan-400" /> 8 Transparent Indicators (Configurable Weights)
          </h2>
          <button
            disabled={saving}
            onClick={handleRecalculate}
            className="px-3.5 py-1.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-xs font-bold text-white"
          >
            {saving ? "Recalculating..." : "Apply Weights & Save Snapshot"}
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3 text-xs">
          {(health?.categories || []).map((c: any) => (
            <div key={c.key} className="p-3.5 rounded-xl bg-slate-950 border border-slate-800 space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-bold text-white">{c.label}</span>
                <span className={`font-mono font-bold ${c.score >= 85 ? "text-emerald-400" : c.score >= 65 ? "text-amber-400" : "text-red-400"}`}>
                  {c.score}/100
                </span>
              </div>
              <div className="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden">
                <div
                  className={`h-full ${c.score >= 85 ? "bg-emerald-500" : c.score >= 65 ? "bg-amber-500" : "bg-red-500"}`}
                  style={{ width: `${c.score}%` }}
                />
              </div>
              <p className="text-[11px] text-slate-400">{c.evidence}</p>
              <div className="pt-1 border-t border-slate-800/80 flex items-center justify-between gap-2">
                <label className="text-[10px] text-slate-400">Weight: {Math.round((weights[c.key] ?? c.weight) * 100)}%</label>
                <input
                  type="range"
                  min={0}
                  max={0.4}
                  step={0.02}
                  value={weights[c.key] ?? c.weight}
                  onChange={(e) => setWeights((prev) => ({ ...prev, [c.key]: parseFloat(e.target.value) }))}
                  className="w-24 accent-cyan-400"
                />
              </div>
            </div>
          ))}
        </div>

        {(health?.recommended_actions || []).length > 0 && (
          <div className="p-3.5 rounded-xl bg-amber-950/25 border border-amber-500/35 space-y-1.5 text-xs">
            <div className="font-bold text-amber-300">Recommended Corrective Actions</div>
            {health.recommended_actions.map((a: any, idx: number) => (
              <div key={idx} className="text-slate-200">
                • <strong>[{a.category}]</strong> {a.action}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Early Warning System */}
      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4 text-xs">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-base font-bold text-white flex items-center gap-2">
              <ShieldAlert className="w-4 h-4 text-amber-400" /> Proactive Early Warning System ({warnings?.total_warnings ?? 0})
            </h2>
            <p className="text-[11px] text-slate-400 mt-0.5">{warnings?.detection_methodology}</p>
          </div>
          <div className="flex flex-wrap gap-1.5">
            {["all", "critical", "high", "medium", "watch"].map((sev) => (
              <button
                key={sev}
                onClick={() => setSevFilter(sev)}
                className={`px-2.5 py-1 rounded-lg uppercase text-[10px] font-bold border ${
                  sevFilter === sev ? "bg-blue-600/30 border-blue-500 text-white" : "bg-slate-950 border-slate-800 text-slate-400"
                }`}
              >
                {sev} {sev !== "all" ? `(${warnings?.by_severity?.[sev] ?? 0})` : ""}
              </button>
            ))}
          </div>
        </div>

        {filteredWarnings.length === 0 ? (
          <div className="p-5 rounded-xl bg-emerald-950/25 border border-emerald-500/30 text-emerald-200">
            No early warnings matching this severity filter.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {filteredWarnings.map((w: any) => (
              <div key={w.warning_code} className="p-3.5 rounded-xl bg-slate-950 border border-slate-800 space-y-1.5">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono text-cyan-400 font-bold">{w.warning_code} • {w.category}</span>
                  <span className={`px-2 py-0.5 rounded text-[10px] uppercase font-bold ${
                    w.severity === "critical" ? "bg-red-500/20 text-red-300" :
                    w.severity === "high" ? "bg-orange-500/20 text-orange-300" :
                    w.severity === "medium" ? "bg-amber-500/20 text-amber-300" : "bg-slate-800 text-slate-300"
                  }`}>
                    {w.severity}
                  </span>
                </div>
                <div className="font-semibold text-white">{w.title}</div>
                <div className="text-[11px] text-slate-400">{(w.evidence || []).join(" ")}</div>
                <div className="text-[11px] text-emerald-300 pt-1">Action: {w.recommended_action}</div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
