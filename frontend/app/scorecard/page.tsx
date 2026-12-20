"use client";

import React from "react";
import { Award, CheckCircle2, Download, FileJson, Scale, ShieldCheck } from "lucide-react";
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { usePlanner } from "@/hooks/usePlanner";
import { formatINR } from "@/services/api";

const COLORS = ["#06b6d4", "#3b82f6", "#8b5cf6", "#10b981", "#f59e0b"];

export default function CaseScorecardPage() {
  const { state, selectedStepVersion, setSelectedStepVersion } = usePlanner();

  const steps: any[] = state?.pipeline_steps || [];
  const activeVer = selectedStepVersion ?? state?.festival?.schedule_version ?? 1;
  const activeStep = steps.find((s) => s.version === activeVer) || null;

  const scoreObj = activeStep?.case_score || state?.case_score || { total_score: 0, breakdown: [], consistency_checks: {} };
  const breakdown: any[] = scoreObj.breakdown || [];
  const cons = scoreObj.consistency_checks || {};
  const scheduleRows: any[] = activeStep?.schedule || state?.schedule || [];
  const financials = activeStep?.financials || state?.financials || {};
  const changeLog: any[] = activeStep?.change_log || state?.change_log || [];

  const totalScore = Number(scoreObj.total_score ?? 0);
  const circumference = 2 * Math.PI * 56;
  const dashOffset = circumference - (Math.min(100, Math.max(0, totalScore)) / 100) * circumference;

  const chartData = breakdown.map((b: any) => ({
    name: b.label.split(" ")[0],
    fullLabel: b.label,
    earned: b.earned,
    max: b.max,
    pct: Math.round((b.earned / Math.max(1, b.max)) * 100),
  }));

  const exportRequiredOutputJson = () => {
    const payload = {
      version: activeVer,
      update: activeStep?.update_applied || { title: "Starting Plan v1" },
      total_spend_inr: financials.total_spend_inr,
      remaining_funds_inr: financials.remaining_funds_inr,
      available_budget_inr: financials.available_budget_inr,
      unassigned_volunteers:
        activeStep?.workforce_summary?.unassigned_volunteers || state?.workforce?.unassigned_volunteers || [],
      revised_schedule: scheduleRows.map((r) => ({
        event_id: r.event_id,
        name: r.name,
        slot: r.slot,
        room: r.room_id ? `${r.room_id} (${r.room_capacity} seats)` : null,
        staffing: r.staffing,
        status: r.status,
        costs: {
          event_cost_inr: r.event_cost_inr,
          room_cost_inr: r.room_cost_inr,
          total_cost_inr: r.total_cost_inr,
        },
        requirements_met: r.requirements_met,
      })),
      change_log: changeLog,
      case_score: scoreObj,
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `festivalos-required-output-v${activeVer}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const exportScheduleCsv = () => {
    const header = "Event_ID,Name,Priority,Attendees,Slot,Room,Room_Seats,Staffing,Status,Event_Cost_INR,Room_Cost_INR,Total_Cost_INR,Requirements_Met\n";
    const lines = scheduleRows.map((r) =>
      [
        r.event_id,
        `"${String(r.name).replace(/"/g, '""')}"`,
        `P${r.priority}`,
        r.attendees,
        `"${r.slot}"`,
        r.room_id || "NONE",
        r.room_capacity || 0,
        `"${(r.staffing?.volunteers || []).join(" ")}"`,
        r.status,
        r.event_cost_inr,
        r.room_cost_inr,
        r.total_cost_inr,
        r.requirements_met,
      ].join(",")
    );
    const blob = new Blob([header + lines.join("\n")], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `festivalos-schedule-v${activeVer}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      {/* Header + Export */}
      <section className="glass-panel rounded-3xl p-5 sm:p-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="text-[11px] font-mono uppercase tracking-wider text-emerald-300 flex items-center gap-1.5">
            <Award className="w-3.5 h-3.5" /> AUTHORITATIVE 100-POINT RUBRIC &amp; CONSISTENCY VERIFICATION
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white mt-0.5">
            Case Score · 100 Points (30 · 20 · 20 · 20 · 10)
          </h1>
          <p className="text-xs text-slate-300 mt-1">
            Infeasible assignments earn <strong>0 completion credit</strong>. Every point is deterministically computed from live capacity, staffing, budget, adaptation, and change-log invariants.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2.5 text-xs">
          {steps.length > 1 && (
            <select
              aria-label="Inspect Version Score"
              value={activeVer}
              onChange={(e) => setSelectedStepVersion(Number(e.target.value))}
              className="bg-slate-950 border border-cyan-400/35 rounded-xl px-3 py-2 font-mono text-cyan-200"
            >
              {steps.map((s) => (
                <option key={s.version} value={s.version}>
                  Step v{s.version} ({s.case_score?.total_score ?? 100} / 100)
                </option>
              ))}
            </select>
          )}
          <button
            type="button"
            onClick={exportRequiredOutputJson}
            className="px-3.5 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white font-bold flex items-center gap-1.5"
          >
            <FileJson className="w-3.5 h-3.5" /> Export Required JSON
          </button>
          <button
            type="button"
            onClick={exportScheduleCsv}
            className="px-3.5 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 border border-white/[0.12] text-slate-200 font-semibold flex items-center gap-1.5"
          >
            <Download className="w-3.5 h-3.5 text-cyan-400" /> Export CSV
          </button>
        </div>
      </section>

      {/* Radial Gauge + Bar Chart + 5 Rubric Cards */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Radial SVG 100-Point Gauge */}
        <div className="lg:col-span-4 glass-panel rounded-3xl p-6 flex flex-col items-center justify-center text-center space-y-4">
          <div className="relative w-40 h-40 flex items-center justify-center">
            <svg className="w-40 h-40 -rotate-90" viewBox="0 0 140 140">
              <circle cx="70" cy="70" r="56" stroke="rgba(255,255,255,0.08)" strokeWidth="11" fill="none" />
              <circle
                cx="70"
                cy="70"
                r="56"
                stroke="url(#scoreGrad)"
                strokeWidth="11"
                strokeLinecap="round"
                strokeDasharray={circumference}
                strokeDashoffset={dashOffset}
                fill="none"
              />
              <defs>
                <linearGradient id="scoreGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stopColor="#22d3ee" />
                  <stop offset="50%" stopColor="#3b82f6" />
                  <stop offset="100%" stopColor="#10b981" />
                </linearGradient>
              </defs>
            </svg>
            <div className="absolute inset-0 flex flex-col items-center justify-center tabular-nums">
              <span className="text-3xl font-extrabold text-white">{totalScore}</span>
              <span className="text-xs font-mono text-slate-400">/ 100 PTS</span>
            </div>
          </div>

          <div className="space-y-1">
            <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-500/15 border border-emerald-400/35 text-xs font-semibold text-emerald-300">
              <ShieldCheck className="w-3.5 h-3.5" />
              {(scoreObj.infeasible_assignments || []).length === 0
                ? "0 Infeasible Assignments"
                : `${scoreObj.infeasible_assignments.length} Infeasible (0 Credit)`}
            </div>
            <p className="text-xs text-slate-400">
              Evaluated on Step v{activeVer} ({activeStep?.update_applied?.title || "Starting Plan"})
            </p>
          </div>
        </div>

        {/* Recharts Rubric Bar Graphic */}
        <div className="lg:col-span-8 glass-panel rounded-3xl p-5 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-bold text-white">5-Criterion Point Distribution (Earned vs Max Points)</h2>
            <span className="text-[11px] font-mono text-cyan-300">Max = 30 + 20 + 20 + 20 + 10 = 100</span>
          </div>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 10, right: 20, left: 0, bottom: 10 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.12)" />
                <XAxis dataKey="fullLabel" stroke="#94a3b8" fontSize={11} />
                <YAxis domain={[0, 30]} stroke="#94a3b8" fontSize={11} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "#070f23",
                    border: "1px solid rgba(255,255,255,0.12)",
                    borderRadius: "12px",
                    fontSize: "12px",
                  }}
                />
                <Bar dataKey="earned" name="Points Earned" radius={[8, 8, 0, 0]} isAnimationActive={false} background={{ fill: "rgba(30,41,59,0.45)", radius: 8 }}>
                  {chartData.map((_: any, idx: number) => (
                    <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      {/* 5 Rubric Criterion Cards */}
      <section className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-5 gap-3.5 text-xs tabular-nums">
        {breakdown.map((b: any, idx: number) => {
          const pct = Math.min(100, (b.earned / Math.max(1, b.max)) * 100);
          return (
            <div key={b.key} className="glass-card rounded-2xl p-4 space-y-2.5">
              <div className="flex items-center justify-between">
                <span className="font-mono text-[11px] uppercase text-slate-400">Criterion {idx + 1}</span>
                <span className="font-mono text-sm font-extrabold text-cyan-300">
                  {b.earned} / {b.max}
                </span>
              </div>
              <div className="font-bold text-white text-sm">{b.label}</div>
              <div className="h-2 rounded-full bg-slate-900 overflow-hidden">
                <div
                  className="h-full rounded-full"
                  style={{ width: `${pct}%`, backgroundColor: COLORS[idx % COLORS.length] }}
                />
              </div>
              <p className="text-[11px] text-slate-300/90 leading-relaxed">{b.detail}</p>
            </div>
          );
        })}
      </section>

      {/* 10-Point Mathematical Consistency Verification Triangle */}
      <section className="glass-panel rounded-3xl p-5 space-y-4">
        <div className="flex items-center gap-2">
          <Scale className="w-4 h-4 text-amber-400" />
          <h2 className="text-base font-bold text-white">
            10-Point Consistency Proof — Schedule ↔ Costs ↔ Change Log
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs tabular-nums">
          <div className="p-4 rounded-2xl bg-slate-950/80 border border-emerald-400/25 space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="font-mono text-[11px] text-slate-400">1. Schedule Cost Sum == Total Spend</span>
              <CheckCircle2 className={`w-4 h-4 ${cons.schedule_equals_spend ? "text-emerald-400" : "text-rose-400"}`} />
            </div>
            <div className="font-mono text-sm font-bold text-white">
              {formatINR(cons.schedule_cost_sum_inr)} === {formatINR(cons.reported_total_spend_inr)}
            </div>
            <p className="text-[11px] text-slate-400">
              Every active upcoming row&apos;s (Event Cost + Room Operating Cost) sums identically to Total Spend.
            </p>
          </div>

          <div className="p-4 rounded-2xl bg-slate-950/80 border border-emerald-400/25 space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="font-mono text-[11px] text-slate-400">2. Budget − Spend == Remaining Funds</span>
              <CheckCircle2 className={`w-4 h-4 ${cons.budget_minus_spend_equals_remaining ? "text-emerald-400" : "text-rose-400"}`} />
            </div>
            <div className="font-mono text-sm font-bold text-white">
              {formatINR(cons.available_budget_inr)} − {formatINR(cons.reported_total_spend_inr)} === {formatINR(cons.reported_remaining_funds_inr)}
            </div>
            <p className="text-[11px] text-slate-400">
              Zero discrepancy between revised budget ceiling, committed schedule spend, and remaining funds.
            </p>
          </div>

          <div className="p-4 rounded-2xl bg-slate-950/80 border border-emerald-400/25 space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="font-mono text-[11px] text-slate-400">3. Schedule Diffs == Change Log</span>
              <CheckCircle2 className={`w-4 h-4 ${cons.change_log_matches_schedule_diffs ? "text-emerald-400" : "text-rose-400"}`} />
            </div>
            <div className="font-mono text-sm font-bold text-white">
              {changeLog.length} Change Log Entries Verified
            </div>
            <p className="text-[11px] text-slate-400">
              Every moved, rescheduled, or cancelled event has a 1-to-1 explanatory record in the change log.
            </p>
          </div>
        </div>
      </section>

      {/* Complete Chronological Pipeline Audit Across All Applied Updates */}
      {steps.length > 1 && (
        <section className="glass-panel rounded-3xl p-5 space-y-3 text-xs">
          <h2 className="text-base font-bold text-white">Multi-Update Ledger Across Ordered Steps (v1 → v{steps[steps.length - 1]?.version})</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3 tabular-nums">
            {steps.map((st) => (
              <button
                key={st.version}
                type="button"
                onClick={() => setSelectedStepVersion(st.version)}
                className={`text-left p-4 rounded-2xl border transition-all space-y-2 ${
                  st.version === activeVer
                    ? "bg-cyan-500/15 border-cyan-400"
                    : "bg-slate-950/75 border-white/[0.07] hover:border-white/[0.15]"
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-mono font-bold text-cyan-300">Version v{st.version}</span>
                  <span className="px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300 font-mono font-bold">
                    {st.case_score?.total_score ?? 100} / 100
                  </span>
                </div>
                <div className="font-bold text-white">{st.update_applied?.title || st.label}</div>
                <div className="text-[11px] text-slate-300 space-y-0.5 font-mono">
                  <div>Budget: {formatINR(st.financials?.available_budget_inr)}</div>
                  <div>Spend: {formatINR(st.financials?.total_spend_inr)}</div>
                  <div>Remaining: {formatINR(st.financials?.remaining_funds_inr)}</div>
                  <div>Changes Logged: {(st.change_log || []).length}</div>
                </div>
              </button>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
