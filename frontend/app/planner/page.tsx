"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Calendar, CheckCircle2, Cpu, History, Play, ShieldAlert } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function FestivalPlannerPage() {
  const [conflicts, setConflicts] = useState<any>(null);
  const [versions, setVersions] = useState<any[]>([]);
  const [runs, setRuns] = useState<any[]>([]);
  const [lastRun, setLastRun] = useState<any>(null);
  const [busy, setBusy] = useState(false);

  const loadPlanner = useCallback(async () => {
    const [cf, vr, rn] = await Promise.all([
      apiFetch("/api/optimization/conflicts"),
      apiFetch("/api/optimization/versions"),
      apiFetch("/api/optimization/runs"),
    ]);
    setConflicts(cf);
    setVersions(vr);
    setRuns(rn);
  }, []);

  useEffect(() => {
    loadPlanner();
  }, [loadPlanner]);

  const executeSolver = async () => {
    setBusy(true);
    try {
      const res = await apiFetch("/api/optimization/run?apply_immediately=false", { method: "POST" });
      setLastRun(res);
      await loadPlanner();
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <Calendar className="w-5 h-5 text-cyan-400" /> Intelligent Festival Planner (Google OR-Tools CP-SAT)
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Constraint-programming optimization enforcing all 12 hard constraints with honest OPTIMAL vs FEASIBLE reporting.
          </p>
        </div>
        <button
          disabled={busy}
          onClick={executeSolver}
          className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-xs font-bold text-white"
        >
          <Play className="w-4 h-4" />
          {busy ? "Solving CP-SAT Model..." : "Run Fresh OR-Tools CP-SAT Verification Solve"}
        </button>
      </div>

      {/* Live 12-Hard-Constraint Validator Card */}
      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-sm font-bold text-white">
            Live Schedule Independent 12-Hard-Constraint Verification
          </h2>
          <span
            className={`px-2.5 py-1 rounded-full text-xs font-bold ${
              conflicts?.all_constraints_valid
                ? "bg-emerald-500/20 text-emerald-300 border border-emerald-500/40"
                : "bg-red-500/20 text-red-300 border border-red-500/40"
            }`}
          >
            {conflicts?.all_constraints_valid
              ? "12 / 12 HARD CONSTRAINTS SATISFIED"
              : `${conflicts?.violation_count || 0} ACTIVE CONFLICT(S) DETECTED`}
          </span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5 text-xs">
          {(conflicts?.constraint_checks || []).map((c: any) => (
            <div
              key={c.constraint_code}
              className={`p-3 rounded-xl border ${
                c.passed ? "bg-slate-950/75 border-slate-800" : "bg-red-950/40 border-red-500/40"
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="font-mono text-cyan-400 font-bold">{c.constraint_code}</span>
                {c.passed ? (
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                ) : (
                  <ShieldAlert className="w-4 h-4 text-red-400" />
                )}
              </div>
              <div className="font-semibold text-white mt-1">{c.constraint_name}</div>
              {c.violations?.length > 0 && (
                <div className="text-[11px] text-red-300 mt-1">{c.violations[0]}</div>
              )}
            </div>
          ))}
        </div>
      </div>

      {lastRun && (
        <div className="p-4 rounded-2xl bg-blue-950/35 border border-blue-500/40 text-xs space-y-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="font-bold text-white text-sm flex items-center gap-2">
              <Cpu className="w-4 h-4 text-cyan-400" /> Latest CP-SAT Diagnostic Run: {lastRun.run_code}
            </div>
            <span className="font-mono text-cyan-300">
              Status: {lastRun.solver_status} (Proven Optimal: {String(lastRun.is_proven_optimal)}) • {lastRun.runtime_ms}ms
            </span>
          </div>
          <div className="text-slate-300">
            Scheduled: <strong>{lastRun.scheduled_count}</strong> ({lastRun.completed_locked_count} Completed Locked) • Cancelled:{" "}
            <strong>{lastRun.cancelled_count}</strong> • Objective: <strong>{lastRun.objective_value}</strong> • Spend: <strong>₹{lastRun.total_spend?.toLocaleString("en-IN")}</strong> • Remaining:{" "}
            <strong>₹{lastRun.remaining_budget?.toLocaleString("en-IN")}</strong>
          </div>
          {(lastRun.allocations || []).length > 0 && (
            <div className="pt-2 border-t border-blue-500/30 space-y-1.5">
              <div className="font-bold text-cyan-300 uppercase text-[11px]">Original Plan vs Optimized Plan Comparison &amp; Solver Explanations</div>
              <div className="overflow-x-auto max-h-64 overflow-y-auto">
                <table className="w-full text-left border-collapse text-[11px]">
                  <thead>
                    <tr className="border-b border-slate-800 text-slate-400">
                      <th className="py-1.5 pr-2">Event</th>
                      <th className="py-1.5 pr-2">Change</th>
                      <th className="py-1.5 pr-2">Original Venue / Time</th>
                      <th className="py-1.5 pr-2">Optimized Venue / Time</th>
                      <th className="py-1.5">Why (Solver Explanation)</th>
                    </tr>
                  </thead>
                  <tbody>
                    {lastRun.allocations.map((a: any) => (
                      <tr key={a.event_code} className="border-b border-slate-800/60">
                        <td className="py-1.5 pr-2 font-mono text-cyan-300">{a.event_code}</td>
                        <td className="py-1.5 pr-2 uppercase text-[10px] font-bold text-violet-300">{a.change_type || "unchanged"}</td>
                        <td className="py-1.5 pr-2 text-slate-400">{a.original_venue_name || "—"} ({a.original_time_label || "—"})</td>
                        <td className="py-1.5 pr-2 text-white">{a.venue_name || "Cancelled"} ({a.time_label || "—"})</td>
                        <td className="py-1.5 text-slate-300">{a.explanation || a.unscheduled_reason || "Satisfies all 12 hard constraints."}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Schedule Versions & Optimization Run Log */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2.5">
          <h2 className="text-sm font-bold text-white flex items-center gap-1.5">
            <History className="w-4 h-4 text-violet-400" /> Immutable Schedule Version Lineage
          </h2>
          <div className="space-y-2 max-h-72 overflow-y-auto text-xs">
            {versions.map((v) => (
              <div key={v.version_number} className="p-3 rounded-xl bg-slate-950 border border-slate-800">
                <div className="flex justify-between">
                  <span className="font-mono font-bold text-cyan-300">Schedule v{v.version_number}</span>
                  <span className="text-slate-400">by {v.created_by}</span>
                </div>
                <div className="text-white font-semibold mt-0.5">{v.label}</div>
                <div className="text-[10px] text-slate-500 mt-0.5">{v.created_at}</div>
              </div>
            ))}
          </div>
        </div>

        <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2.5">
          <h2 className="text-sm font-bold text-white">Historical OR-Tools CP-SAT Solver Runs</h2>
          <div className="space-y-2 max-h-72 overflow-y-auto text-xs">
            {runs.map((r) => (
              <div key={r.id} className="p-3 rounded-xl bg-slate-950 border border-slate-800 flex items-center justify-between">
                <div>
                  <div className="font-mono text-cyan-400">
                    {r.run_code} • {r.strategy_code}
                  </div>
                  <div className="text-slate-300 mt-0.5">
                    Scheduled {r.scheduled_count} • Spend ₹{r.total_spend.toLocaleString("en-IN")} • {r.runtime_ms}ms
                  </div>
                </div>
                <span className="px-2 py-0.5 rounded bg-slate-800 font-mono text-[10px] text-emerald-300">
                  {r.solver_status}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}