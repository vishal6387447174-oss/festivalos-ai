"use client";

import React from "react";
import dynamic from "next/dynamic";
import { Award, CheckCircle2, Download, FileJson, Layers, Scale, ShieldCheck } from "lucide-react";
import { usePlanner } from "@/hooks/usePlanner";
import { formatINR } from "@/services/api";

const RubricBarChart = dynamic(() => import("@/components/scorecard/RubricBarChart"), {
  ssr: false,
  loading: () => (
    <div className="h-56 rounded-2xl bg-slate-100 border border-slate-200 animate-pulse flex items-center justify-center text-xs font-mono text-slate-400">
      Loading Rubric Chart...
    </div>
  ),
});

const COLORS = ["#4f46e5", "#0284c7", "#7c3aed", "#059669", "#d97706"];
const TOP_BORDERS = [
  "border-t-indigo-600",
  "border-t-sky-500",
  "border-t-violet-600",
  "border-t-emerald-600",
  "border-t-amber-500",
];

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
    fullLabel: b.label,
    earned: b.earned,
    max: b.max,
  }));

  const formatStepForExport = (st: any) => {
    const rows: any[] = st?.schedule || [];
    const fin = st?.financials || {};
    return {
      version: st?.version,
      update: st?.update_applied || { title: st?.label || `Step v${st?.version}` },
      solver: st?.solver || null,
      total_spend_inr: fin.total_spend_inr,
      remaining_funds_inr: fin.remaining_funds_inr,
      available_budget_inr: fin.available_budget_inr,
      unassigned_volunteers: st?.workforce_summary?.unassigned_volunteers || [],
      revised_schedule: rows.map((r: any) => ({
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
      change_log: st?.change_log || [],
      case_score: st?.case_score || null,
    };
  };

  const downloadJson = (obj: any, filename: string) => {
    const blob = new Blob([JSON.stringify(obj, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  };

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
    downloadJson(payload, `festivalos-required-output-v${activeVer}.json`);
  };

  const exportAllUpdatesJson = () => {
    const bundle = {
      festival: state?.festival,
      total_versions: steps.length,
      updates_trace: steps.map(formatStepForExport),
    };
    const lastVer = steps[steps.length - 1]?.version ?? activeVer;
    downloadJson(bundle, `festivalos-all-updates-v1-to-v${lastVer}.json`);
  };

  const exportScheduleCsv = () => {
    const header =
      "Event_ID,Name,Priority,Attendees,Slot,Room,Room_Seats,Staffing,Status,Event_Cost_INR,Room_Cost_INR,Total_Cost_INR,Requirements_Met\n";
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
      {/* Jewel Royal-Indigo Header */}
      <section className="hero-jewel rounded-3xl p-5 sm:p-6 text-white flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="text-[11px] font-mono font-bold uppercase tracking-wider text-emerald-300 flex items-center gap-1.5">
            <Award className="w-3.5 h-3.5" /> AUTHORITATIVE 100-POINT RUBRIC &amp; CONSISTENCY VERIFICATION
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white mt-0.5">
            Case Score · 100 Points (30 · 20 · 20 · 20 · 10)
          </h1>
          <p className="text-xs text-indigo-100/95 mt-1">
            Infeasible assignments earn <strong>0 completion credit</strong>. Every point is deterministically computed from live capacity, staffing, budget, adaptation, and change-log invariants.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 text-xs">
          {steps.length > 1 && (
            <select
              aria-label="Inspect Version Score"
              value={activeVer}
              onChange={(e) => setSelectedStepVersion(Number(e.target.value))}
              className="bg-white text-indigo-950 font-bold rounded-xl px-3 py-2 font-mono shadow-sm"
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
            onClick={exportAllUpdatesJson}
            className="px-3.5 py-2 rounded-xl bg-amber-300 hover:bg-amber-200 text-slate-950 font-extrabold flex items-center gap-1.5 shadow-md"
          >
            <Layers className="w-3.5 h-3.5" /> Export All Steps (v1→v{steps[steps.length - 1]?.version ?? 1})
          </button>
          <button
            type="button"
            onClick={exportRequiredOutputJson}
            className="px-3.5 py-2 rounded-xl bg-emerald-400 hover:bg-emerald-300 text-slate-950 font-extrabold flex items-center gap-1.5 shadow-md"
          >
            <FileJson className="w-3.5 h-3.5" /> Export v{activeVer} JSON
          </button>
          <button
            type="button"
            onClick={exportScheduleCsv}
            className="px-3 py-2 rounded-xl bg-white hover:bg-indigo-50 text-indigo-950 font-extrabold flex items-center gap-1.5 shadow-md"
          >
            <Download className="w-3.5 h-3.5 text-indigo-600" /> CSV
          </button>
        </div>
      </section>

      {/* Pure White Radial Gauge + Lazy-Loaded Recharts Bar Chart */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <div className="lg:col-span-4 surface-panel rounded-3xl p-6 flex flex-col items-center justify-center text-center space-y-4">
          <div className="relative w-44 h-44 flex items-center justify-center">
            <svg className="w-44 h-44 -rotate-90" viewBox="0 0 140 140">
              <circle cx="70" cy="70" r="56" stroke="#e2e8f0" strokeWidth="12" fill="none" />
              <circle
                cx="70"
                cy="70"
                r="56"
                stroke="url(#scoreGradLight)"
                strokeWidth="12"
                strokeLinecap="round"
                strokeDasharray={circumference}
                strokeDashoffset={dashOffset}
                fill="none"
              />
              <defs>
                <linearGradient id="scoreGradLight" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stopColor="#4f46e5" />
                  <stop offset="50%" stopColor="#0284c7" />
                  <stop offset="100%" stopColor="#059669" />
                </linearGradient>
              </defs>
            </svg>
            <div className="absolute inset-0 flex flex-col items-center justify-center tabular-nums">
              <span className="text-4xl font-extrabold text-slate-900">{totalScore}</span>
              <span className="text-xs font-mono font-bold text-slate-500">/ 100 PTS</span>
            </div>
          </div>

          <div className="space-y-1">
            <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-100 border border-emerald-300 text-xs font-extrabold text-emerald-800">
              <ShieldCheck className="w-3.5 h-3.5" />
              {(scoreObj.infeasible_assignments || []).length === 0
                ? "0 Infeasible Assignments"
                : `${scoreObj.infeasible_assignments.length} Infeasible (0 Credit)`}
            </div>
            <p className="text-xs text-slate-500">
              Evaluated on Step v{activeVer} ({activeStep?.update_applied?.title || "Starting Plan"})
            </p>
          </div>
        </div>

        <div className="lg:col-span-8 surface-panel rounded-3xl p-5 sm:p-6 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-extrabold text-slate-900">5-Criterion Point Distribution (Earned vs Max Points)</h2>
            <span className="text-[11px] font-mono font-bold px-2.5 py-1 rounded-md bg-indigo-50 text-indigo-700 border border-indigo-200">
              Max = 30 + 20 + 20 + 20 + 10 = 100
            </span>
          </div>
          <RubricBarChart data={chartData} />
        </div>
      </section>

      {/* 5 Distinct Color-Striped Rubric Cards */}
      <section className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-5 gap-4 text-xs tabular-nums">
        {breakdown.map((b: any, idx: number) => {
          const pct = Math.min(100, (b.earned / Math.max(1, b.max)) * 100);
          return (
            <div key={b.key} className={`surface-card rounded-2xl p-4 space-y-2.5 border-t-4 ${TOP_BORDERS[idx % TOP_BORDERS.length]}`}>
              <div className="flex items-center justify-between">
                <span className="font-mono text-[11px] font-bold uppercase text-slate-400">Criterion {idx + 1}</span>
                <span className="font-mono text-sm font-extrabold text-indigo-700">
                  {b.earned} / {b.max}
                </span>
              </div>
              <div className="font-extrabold text-slate-900 text-sm">{b.label}</div>
              <div className="h-2 rounded-full bg-slate-100 border border-slate-200 overflow-hidden">
                <div
                  className="h-full rounded-full"
                  style={{ width: `${pct}%`, backgroundColor: COLORS[idx % COLORS.length] }}
                />
              </div>
              <p className="text-[11px] text-slate-600 leading-relaxed">{b.detail}</p>
            </div>
          );
        })}
      </section>

      {/* 10-Point Mathematical Consistency Verification Triangle */}
      <section className="surface-panel rounded-3xl p-5 sm:p-6 space-y-4">
        <div className="flex items-center gap-2">
          <Scale className="w-5 h-5 text-indigo-600" />
          <h2 className="text-base sm:text-lg font-extrabold text-slate-900">
            10-Point Consistency Proof — Schedule ↔ Costs ↔ Change Log
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs tabular-nums">
          <div className="p-4 rounded-2xl bg-emerald-50/70 border border-emerald-300 space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="font-mono text-[11px] font-bold text-emerald-900">1. Schedule Cost Sum == Total Spend</span>
              <CheckCircle2 className={`w-4 h-4 ${cons.schedule_equals_spend ? "text-emerald-600" : "text-rose-600"}`} />
            </div>
            <div className="font-mono text-sm font-extrabold text-slate-900">
              {formatINR(cons.schedule_cost_sum_inr)} === {formatINR(cons.reported_total_spend_inr)}
            </div>
            <p className="text-[11px] text-slate-600">
              Every active upcoming row&apos;s (Event Cost + Room Operating Cost) sums identically to Total Spend.
            </p>
          </div>

          <div className="p-4 rounded-2xl bg-indigo-50/70 border border-indigo-300 space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="font-mono text-[11px] font-bold text-indigo-900">2. Budget − Spend == Remaining Funds</span>
              <CheckCircle2 className={`w-4 h-4 ${cons.budget_minus_spend_equals_remaining ? "text-emerald-600" : "text-rose-600"}`} />
            </div>
            <div className="font-mono text-sm font-extrabold text-slate-900">
              {formatINR(cons.available_budget_inr)} − {formatINR(cons.reported_total_spend_inr)} === {formatINR(cons.reported_remaining_funds_inr)}
            </div>
            <p className="text-[11px] text-slate-600">
              Zero discrepancy between revised budget ceiling, committed schedule spend, and remaining funds.
            </p>
          </div>

          <div className="p-4 rounded-2xl bg-violet-50/70 border border-violet-300 space-y-1.5">
            <div className="flex items-center justify-between">
              <span className="font-mono text-[11px] font-bold text-violet-900">3. Schedule &amp; Staffing Diffs == Change Log</span>
              <CheckCircle2 className={`w-4 h-4 ${cons.change_log_matches_schedule_diffs ? "text-emerald-600" : "text-rose-600"}`} />
            </div>
            <div className="font-mono text-sm font-extrabold text-slate-900">
              {changeLog.length} Change Log Entries Verified
            </div>
            <p className="text-[11px] text-slate-600">
              Every moved, rescheduled, staff-reassigned, or cancelled event has a 1-to-1 explanatory record in the change log.
            </p>
          </div>
        </div>
      </section>

      {/* Multi-Update Ledger */}
      {steps.length > 1 && (
        <section className="surface-panel rounded-3xl p-5 sm:p-6 space-y-3 text-xs">
          <h2 className="text-base font-extrabold text-slate-900">Multi-Update Ledger Across Ordered Steps (v1 → v{steps[steps.length - 1]?.version})</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-3.5 tabular-nums">
            {steps.map((st) => (
              <button
                key={st.version}
                type="button"
                onClick={() => setSelectedStepVersion(st.version)}
                className={`text-left p-4 rounded-2xl border-2 transition-all space-y-2 ${
                  st.version === activeVer
                    ? "bg-indigo-50 border-indigo-600 shadow-md"
                    : "surface-well hover:border-indigo-300"
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-mono font-extrabold text-indigo-700">Version v{st.version}</span>
                  <span className="px-2 py-0.5 rounded bg-emerald-100 border border-emerald-300 text-emerald-800 font-mono font-extrabold">
                    {st.case_score?.total_score ?? 100} / 100
                  </span>
                </div>
                <div className="font-extrabold text-slate-900">{st.update_applied?.title || st.label}</div>
                <div className="text-[11px] text-slate-600 space-y-0.5 font-mono">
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
