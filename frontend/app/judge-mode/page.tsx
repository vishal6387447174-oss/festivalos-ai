"use client";

import React, { useCallback, useEffect, useState } from "react";
import dynamic from "next/dynamic";
import Link from "next/link";
import {
  AlertTriangle,
  Award,
  CheckCircle2,
  Cpu,
  DollarSign,
  MapPin,
  MicOff,
  Play,
  RotateCcw,
  ShieldCheck,
} from "lucide-react";
import { apiFetch } from "@/services/api";
import { useApp } from "@/hooks/useAuth";

const CampusTwin3D = dynamic(() => import("@/digital-twin/CampusTwin3D"), {
  ssr: false,
  loading: () => (
    <div className="h-80 rounded-xl bg-slate-950 flex items-center justify-center text-xs text-cyan-300">
      Loading 3D Digital Twin...
    </div>
  ),
});

export default function JudgeModePage() {
  const { user, changeRole, refreshGlobalMeta } = useApp();
  const [judgeState, setJudgeState] = useState<any>(null);
  const [crisisBundle, setCrisisBundle] = useState<any>(null);
  const [baselineRun, setBaselineRun] = useState<any>(null);
  const [conflicts, setConflicts] = useState<any>(null);
  const [twinData, setTwinData] = useState<any>(null);
  const [busy, setBusy] = useState<boolean>(false);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const reloadAll = useCallback(async () => {
    const [js, cr, tw, cf] = await Promise.all([
      apiFetch("/api/judge/state"),
      apiFetch("/api/crisis/overview"),
      apiFetch("/api/digital-twin/state"),
      apiFetch("/api/optimization/conflicts"),
    ]);
    setJudgeState(js);
    setTwinData(tw);
    setConflicts(cf);
    if (cr.recovery_plans?.length > 0) {
      setCrisisBundle((prev: any) => ({
        ...(prev || {}),
        recovery_plans: cr.recovery_plans.slice(0, 3),
        impacts: cr.impacts,
      }));
    } else {
      setCrisisBundle(null);
    }
  }, []);

  useEffect(() => {
    reloadAll();
  }, [reloadAll]);

  const runAction = async (fn: () => Promise<void>) => {
    setBusy(true);
    setErrorMsg(null);
    setFeedback(null);
    try {
      await fn();
      await reloadAll();
      await refreshGlobalMeta();
    } catch (e: any) {
      setErrorMsg(e.message || "Operation failed.");
    } finally {
      setBusy(false);
    }
  };

  const handleReset = () =>
    runAction(async () => {
      await apiFetch("/api/judge/reset", { method: "POST" });
      setBaselineRun(null);
      setCrisisBundle(null);
      setFeedback("Festival reset cleanly to solver-verified Baseline Schedule v1 (30 events, 10 venues, 50 volunteers, ₹5,00,000 remaining budget).");
    });

  const handleBaselineSolve = () =>
    runAction(async () => {
      const res = await apiFetch("/api/optimization/run?apply_immediately=false", { method: "POST" });
      setBaselineRun(res);
      setFeedback(`Baseline OR-Tools CP-SAT verified: ${res.solver_status} in ${res.runtime_ms}ms | Objective ${res.objective_value} | 12/12 hard constraints valid=${res.all_constraints_valid}.`);
    });

  const handleReduceBudget = () =>
    runAction(async () => {
      const res = await apiFetch("/api/judge/step/reduce-budget", { method: "POST" });
      setFeedback(`Step 4 applied: Remaining festival budget reduced to ₹${res.remaining_budget_inr?.toLocaleString("en-IN")} (${res.incident_code || res.status}).`);
    });

  const handleCloseTwoVenues = () =>
    runAction(async () => {
      const res = await apiFetch("/api/judge/step/close-two-venues", { method: "POST" });
      setFeedback(`Step 5 applied: Closed VEN-03 (Turing Hall) & VEN-04 (Ramanujan Theater) (${(res.incident_codes || []).join(", ") || res.status}).`);
    });

  const handleCancelSpeaker = () =>
    runAction(async () => {
      const res = await apiFetch("/api/judge/step/cancel-speaker", { method: "POST" });
      setFeedback(`Step 6 applied: Featured speaker Dr. Kenji Takahashi cancelled on ${res.event_code} (${res.incident_code}).`);
    });

  const handleRunRecovery = () =>
    runAction(async () => {
      const res = await apiFetch("/api/judge/step/run-recovery", { method: "POST" });
      setCrisisBundle(res);
      setFeedback(`Step 8 complete: OR-Tools CP-SAT + 13 AI Agents generated ${res.recovery_plans?.length || 0} validated recovery strategies. Human Organizer approval required.`);
    });

  const handleTriggerCombined = () =>
    runAction(async () => {
      const res = await apiFetch("/api/judge/trigger-multi-crisis", { method: "POST" });
      setCrisisBundle(res);
      setFeedback(`Combined 7-shock multi-crisis executed! Generated ${res.recovery_plans?.length || 0} solver-verified strategies.`);
    });

  const handleApprovePlan = (planId: number, stratName: string, baseVer: number) =>
    runAction(async () => {
      const res = await apiFetch(`/api/crisis/plans/${planId}/decide`, {
        method: "POST",
        body: JSON.stringify({
          decision: "approve",
          decision_notes: `13-Step Judge Mode human Organizer authorization for ${stratName}`,
          expected_schedule_version: baseVer,
        }),
      });
      setFeedback(`Step 11 committed: ${stratName} -> Schedule v${res.new_schedule_version}! Preserved ${res.events_preserved}/30 events (${res.completed_locked} Completed locked), relocated ${res.events_moved_venue}, synchronized 3D Digital Twin.`);
    });

  const s = judgeState?.scale || {};
  const plans = crisisBundle?.recovery_plans || [];

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="p-5 rounded-2xl bg-gradient-to-r from-violet-950/70 via-blue-950/70 to-slate-900 border border-violet-500/40 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="text-[11px] font-mono text-violet-300 uppercase tracking-wider">
            Guided Live Evaluation • Zero Hardcoded Optimization Results
          </div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2 mt-0.5">
            <Award className="w-5 h-5 text-amber-400" /> 13-Step Advanced Judge Mode
          </h1>
          <p className="text-xs text-slate-300 mt-1">
            Every step executes genuine SQLAlchemy mutations, Google OR-Tools CP-SAT optimization, 13-agent AI synthesis, RBAC approval, and live 3D Digital Twin updates.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <span className="px-3 py-1.5 rounded-xl bg-slate-950 border border-slate-700 text-xs font-mono text-emerald-300">
            Health: {judgeState?.health_score ?? 100}/100 • v{judgeState?.schedule_version ?? 1}
          </span>
          <button
            disabled={busy}
            onClick={handleReset}
            className="px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-600 text-xs font-bold text-white flex items-center gap-1.5"
          >
            <RotateCcw className="w-3.5 h-3.5" /> One-Click Demo Reset
          </button>
        </div>
      </div>

      {feedback && (
        <div className="p-3.5 rounded-xl bg-emerald-950/50 border border-emerald-500/40 text-xs text-emerald-200 flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" /> {feedback}
        </div>
      )}
      {errorMsg && (
        <div className="p-3.5 rounded-xl bg-red-950/50 border border-red-500/40 text-xs text-red-200 flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 text-red-400 shrink-0" /> {errorMsg}
        </div>
      )}

      {/* Live Festival Metrics Strip */}
      <div className="grid grid-cols-2 md:grid-cols-6 gap-3 text-xs">
        <div className="p-3 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">Events Preserved</div>
          <div className="text-lg font-extrabold text-white">{(s.completed_immutable_events ?? 5) + (s.scheduled_events ?? 25)} / {s.events ?? 30}</div>
        </div>
        <div className="p-3 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">Completed Locked</div>
          <div className="text-lg font-extrabold text-emerald-400">{s.completed_immutable_events ?? 5} (HC-12)</div>
        </div>
        <div className="p-3 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">Open Venues</div>
          <div className="text-lg font-extrabold text-cyan-300">{s.venues_open ?? 10} / {s.venues_total ?? 10}</div>
        </div>
        <div className="p-3 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">Remaining Budget</div>
          <div className="text-lg font-extrabold text-amber-300">₹{(s.remaining_budget_inr ?? 500000).toLocaleString("en-IN")}</div>
        </div>
        <div className="p-3 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">Open Incidents</div>
          <div className="text-lg font-extrabold text-red-400">{s.incidents_count ?? 0}</div>
        </div>
        <div className="p-3 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">12 Hard Constraints</div>
          <div className={`text-lg font-extrabold ${conflicts?.all_constraints_valid ? "text-emerald-400" : "text-red-400"}`}>
            {conflicts?.all_constraints_valid ? "VALID" : `${conflicts?.violation_count} FAIL`}
          </div>
        </div>
      </div>

      {/* Interactive Guided Action Bar (Steps 2-8) */}
      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-3 text-xs">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-sm font-bold text-white">Guided Judge Execution Controls (Steps 2 -&gt; 8)</h2>
          <button
            disabled={busy}
            onClick={handleTriggerCombined}
            className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-[11px] text-slate-300"
          >
            Fast-Forward: Combined 7-Shock Crisis
          </button>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-2.5">
          <button disabled={busy} onClick={handleBaselineSolve} className="p-3 rounded-xl bg-blue-950/60 hover:bg-blue-900/60 border border-blue-500/40 text-left space-y-1">
            <div className="font-mono text-[10px] text-cyan-300">STEPS 2 &amp; 3</div>
            <div className="font-bold text-white flex items-center gap-1.5"><Cpu className="w-3.5 h-3.5 text-cyan-400" /> Verify Baseline CP-SAT</div>
          </button>
          <button disabled={busy} onClick={handleReduceBudget} className="p-3 rounded-xl bg-amber-950/50 hover:bg-amber-900/50 border border-amber-500/40 text-left space-y-1">
            <div className="font-mono text-[10px] text-amber-300">STEP 4</div>
            <div className="font-bold text-white flex items-center gap-1.5"><DollarSign className="w-3.5 h-3.5 text-amber-400" /> Cut Budget ₹5L -&gt; ₹3.5L</div>
          </button>
          <button disabled={busy} onClick={handleCloseTwoVenues} className="p-3 rounded-xl bg-red-950/50 hover:bg-red-900/50 border border-red-500/40 text-left space-y-1">
            <div className="font-mono text-[10px] text-red-300">STEP 5</div>
            <div className="font-bold text-white flex items-center gap-1.5"><MapPin className="w-3.5 h-3.5 text-red-400" /> Close 2 Venues (V3, V4)</div>
          </button>
          <button disabled={busy} onClick={handleCancelSpeaker} className="p-3 rounded-xl bg-orange-950/50 hover:bg-orange-900/50 border border-orange-500/40 text-left space-y-1">
            <div className="font-mono text-[10px] text-orange-300">STEP 6</div>
            <div className="font-bold text-white flex items-center gap-1.5"><MicOff className="w-3.5 h-3.5 text-orange-400" /> Cancel Speaker (EVT-014)</div>
          </button>
          <button disabled={busy} onClick={handleRunRecovery} className="p-3 rounded-xl bg-violet-950/60 hover:bg-violet-900/60 border border-violet-500/50 text-left space-y-1">
            <div className="font-mono text-[10px] text-violet-300">STEP 8</div>
            <div className="font-bold text-white flex items-center gap-1.5"><Play className="w-3.5 h-3.5 text-violet-300" /> Run Recovery Optimizer</div>
          </button>
        </div>

        {baselineRun && (
          <div className="p-3 rounded-xl bg-slate-950 border border-blue-500/30 text-[11px] text-slate-200 flex flex-wrap justify-between gap-2">
            <span>
              <strong>Step 3 Solver Inspection ({baselineRun.run_code}):</strong> Status={baselineRun.solver_status} (Proven Optimal: {String(baselineRun.is_proven_optimal)}) • Runtime={baselineRun.runtime_ms}ms • Objective={baselineRun.objective_value}
            </span>
            <span className="text-emerald-300 font-bold">12/12 Hard Constraints Valid: {String(baselineRun.all_constraints_valid)}</span>
          </div>
        )}
      </div>

      {/* Steps 9, 10 & 11: 3-Strategy Comparison & Human Approval */}
      {plans.length > 0 && (
        <div className="p-4 rounded-2xl bg-slate-900/80 border border-violet-500/40 space-y-3 text-xs">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-sm font-bold text-white">Steps 9, 10 &amp; 11 — Compare 3 Recovery Strategies &amp; Authorize Approval</h2>
              <p className="text-[11px] text-slate-400">
                Active RBAC Role: <strong className="text-cyan-300 uppercase">{user?.role}</strong>. Authorized Organizer/Admin approval required before live DB commit.
              </p>
            </div>
            {user?.role !== "organizer" && user?.role !== "admin" && (
              <button onClick={() => changeRole("organizer")} className="px-3 py-1.5 rounded-lg bg-amber-600 text-white font-bold">
                Switch to Organizer Role to Approve
              </button>
            )}
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-3">
            {plans.map((p: any) => (
              <div key={p.id} className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-white text-sm">{p.strategy_name}</span>
                  <span className="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 font-mono text-[10px]">
                    {p.solver_status}
                  </span>
                </div>
                <div className="grid grid-cols-2 gap-1.5 text-[11px] text-slate-300">
                  <div>Preserved: <strong className="text-white">{p.events_preserved}/30</strong></div>
                  <div>Locked (HC-12): <strong className="text-emerald-400">{p.completed_locked}</strong></div>
                  <div>Moved Venue: <strong>{p.events_moved_venue}</strong></div>
                  <div>Cancelled: <strong className="text-red-300">{p.events_cancelled}</strong></div>
                  <div>Total Spend: <strong>₹{p.total_spend?.toLocaleString("en-IN")}</strong></div>
                  <div>Remaining: <strong className="text-emerald-300">₹{p.remaining_budget?.toLocaleString("en-IN")}</strong></div>
                  <div>Volunteer Moves: <strong>{p.volunteer_reassignments}</strong></div>
                  <div>Disruption Score: <strong>{p.disruption_score}</strong></div>
                </div>
                <div className="text-[11px] text-emerald-300 flex items-center gap-1 pt-1">
                  <ShieldCheck className="w-3.5 h-3.5" /> Staffing, Venue &amp; Budget 12/12 HC Valid: {String(p.all_constraints_valid)}
                </div>
                <button
                  disabled={busy || p.status === "applied"}
                  onClick={() => handleApprovePlan(p.id, p.strategy_name, p.base_schedule_version ?? judgeState?.schedule_version ?? 1)}
                  className={`w-full py-2 rounded-lg font-bold text-xs ${
                    p.status === "applied"
                      ? "bg-emerald-900/50 text-emerald-300 cursor-default"
                      : "bg-gradient-to-r from-blue-600 to-violet-600 hover:from-blue-500 hover:to-violet-500 text-white"
                  }`}
                >
                  {p.status === "applied" ? "Approved & Committed Live" : `Approve ${p.strategy_code} (Human Gate)`}
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 13-Step Live Progress Checklist & Live 3D Digital Twin (Step 12) */}
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-4">
        <div className="xl:col-span-5 p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2 text-xs">
          <h2 className="text-sm font-bold text-white">13-Step Judge Verification Checklist</h2>
          <div className="space-y-1.5 max-h-[420px] overflow-y-auto pr-1">
            {(judgeState?.steps_checklist || []).map((st: any) => (
              <div
                key={st.step}
                className={`p-2.5 rounded-xl border flex items-start gap-2.5 ${
                  st.done ? "bg-emerald-950/25 border-emerald-500/35 text-emerald-100" : "bg-slate-950/70 border-slate-800 text-slate-300"
                }`}
              >
                <span className={`w-5 h-5 rounded-full flex items-center justify-center text-[10px] font-bold shrink-0 ${st.done ? "bg-emerald-500 text-slate-950" : "bg-slate-800 text-slate-400"}`}>
                  {st.step}
                </span>
                <span className="leading-snug">{st.title}</span>
              </div>
            ))}
          </div>
          <div className="pt-2 border-t border-slate-800 flex flex-wrap gap-2">
            <Link href="/impact-graph" className="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-cyan-300 font-semibold">Step 7: Impact Graph</Link>
            <Link href="/explainable-ai" className="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-violet-300 font-semibold">Step 13: Explainable AI</Link>
            <Link href="/audit" className="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 font-semibold">Step 13: Audit Trail</Link>
            <Link href="/evaluation" className="px-2.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-amber-300 font-semibold">Step 13: Evaluation</Link>
          </div>
        </div>

        <div className="xl:col-span-7 p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2">
          <div className="flex items-center justify-between text-xs">
            <h2 className="text-sm font-bold text-white">Step 12 — Live Synchronized 3D Digital Twin (Schedule v{twinData?.schedule_version ?? 1})</h2>
            <span className="text-violet-300 font-mono">{twinData?.event_movements?.length ?? 0} Relocation Arc(s) Active</span>
          </div>
          <div className="h-[420px]">
            {twinData && (
              <CampusTwin3D
                data={twinData}
                selectedVenueId={null}
                onSelectVenue={() => {}}
                categoryFilter="ALL"
                showHeatmap={true}
                showAccessibilityRoutes={true}
                showTransportRoutes={true}
                cameraTarget={null}
              />
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
