"use client";

import React, { useMemo, useState } from "react";
import { motion } from "framer-motion";
import {
  AlertTriangle,
  ArrowRight,
  Building2,
  CheckCircle2,
  ChevronRight,
  Lock,
  MicOff,
  Play,
  Plus,
  Search,
  SlidersHorizontal,
  Sparkles,
  TrendingDown,
  UserCheck,
  UserMinus,
  Wallet,
  X,
  XCircle,
} from "lucide-react";
import { usePlanner } from "@/hooks/usePlanner";
import { formatINR } from "@/services/api";

export default function PipelineStudioPage() {
  const {
    state,
    loading,
    busy,
    activeLabel,
    selectedStepVersion,
    setSelectedStepVersion,
    applyUpdate,
    runOrderedSequence,
    runDemoCase,
    addEvent,
  } = usePlanner();

  const [statusFilter, setStatusFilter] = useState<string>("ALL");
  const [query, setQuery] = useState<string>("");
  const [showUnassigned, setShowUnassigned] = useState<boolean>(false);
  const [showCustomDrawer, setShowCustomDrawer] = useState<boolean>(false);

  // Custom event form state
  const [evCode, setEvCode] = useState("EVT-031");
  const [evName, setEvName] = useState("");
  const [evCat, setEvCat] = useState("Workshop");
  const [evPrio, setEvPrio] = useState(4);
  const [evAtt, setEvAtt] = useState(180);
  const [evCost, setEvCost] = useState(7500);
  const [evVols, setEvVols] = useState(2);

  // Custom disruption controls
  const [customSpeakerEv, setCustomSpeakerEv] = useState("EVT-014");
  const [customVenue1, setCustomVenue1] = useState("VEN-04");
  const [customVenue2, setCustomVenue2] = useState("VEN-08");
  const [customTargetBudget, setCustomTargetBudget] = useState(350000);

  const steps: any[] = state?.pipeline_steps || [];
  const latestVer = state?.festival?.schedule_version ?? 1;
  const activeVer = selectedStepVersion ?? latestVer;

  const activeStep = useMemo(() => {
    return steps.find((s) => s.version === activeVer) || steps[steps.length - 1] || null;
  }, [steps, activeVer]);

  const scheduleRows: any[] = activeStep?.schedule || state?.schedule || [];
  const changeLog: any[] = activeStep?.change_log || state?.change_log || [];
  const financials = activeStep?.financials || state?.financials || {};
  const caseScore = activeStep?.case_score || state?.case_score || {};
  const unassignedVols: any[] =
    activeStep?.workforce_summary?.unassigned_volunteers || state?.workforce?.unassigned_volunteers || [];
  const assignedCount =
    activeStep?.workforce_summary?.assigned_upcoming_count ?? state?.workforce?.assigned_upcoming_count ?? 0;
  const unassignedCount =
    activeStep?.workforce_summary?.unassigned_upcoming_count ?? state?.workforce?.unassigned_upcoming_count ?? 0;

  const spotlight = state?.workshop_spotlight;
  const wsRowInActive = scheduleRows.find((r) => r.event_id === "EVT-016");

  const filteredSchedule = useMemo(() => {
    return scheduleRows.filter((r) => {
      const matchSt = statusFilter === "ALL" || r.status === statusFilter;
      const q = query.trim().toLowerCase();
      const matchQ =
        !q ||
        r.event_id.toLowerCase().includes(q) ||
        r.name.toLowerCase().includes(q) ||
        String(r.room_name || "").toLowerCase().includes(q) ||
        String(r.room_id || "").toLowerCase().includes(q);
      return matchSt && matchQ;
    });
  }, [scheduleRows, statusFilter, query]);

  const counts = useMemo(() => {
    return {
      completed: scheduleRows.filter((r) => r.status === "Completed").length,
      scheduled: scheduleRows.filter((r) => r.status === "Scheduled").length,
      moved: scheduleRows.filter((r) => r.status === "Moved").length,
      cancelled: scheduleRows.filter((r) => r.status === "Cancelled").length,
      credited: scheduleRows.filter((r) => r.requirements_met).length,
    };
  }, [scheduleRows]);

  const handleAddCustomEvent = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!evName.trim()) return;
    await addEvent({
      code: evCode.trim().toUpperCase(),
      name: evName.trim(),
      category: evCat,
      priority: Number(evPrio),
      expected_attendees: Number(evAtt),
      budget_allocation: Number(evCost),
      required_volunteers: Number(evVols),
      required_skills: ["Tech Support"],
    });
    setEvName("");
    setEvCode(`EVT-0${(state?.schedule?.length || 30) + 2}`);
    setShowCustomDrawer(false);
  };

  if (loading && !state) {
    return (
      <div className="space-y-5 animate-pulse">
        <div className="h-36 rounded-3xl bg-slate-900/60 border border-white/[0.06]" />
        <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
          {Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="h-24 rounded-2xl bg-slate-900/60 border border-white/[0.06]" />
          ))}
        </div>
        <div className="h-96 rounded-3xl bg-slate-900/60 border border-white/[0.06]" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <section className="glass-panel rounded-3xl p-5 sm:p-6 relative overflow-hidden">
        <div className="absolute -top-24 -right-24 w-80 h-80 rounded-full bg-cyan-500/10 blur-3xl pointer-events-none" />
        <div className="absolute -bottom-24 -left-24 w-80 h-80 rounded-full bg-violet-500/10 blur-3xl pointer-events-none" />

        <div className="relative z-10 flex flex-col xl:flex-row xl:items-center justify-between gap-5">
          <div className="space-y-1.5 max-w-2xl">
            <div className="inline-flex items-center gap-2 px-2.5 py-1 rounded-full bg-cyan-500/10 border border-cyan-400/25 text-[11px] font-mono font-semibold text-cyan-300">
              <Sparkles className="w-3.5 h-3.5" /> GOOGLE OR-TOOLS CP-SAT · DYNAMIC FESTIVAL PLANNER
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
              Sequential Disruption &amp; Rescheduling Pipeline
            </h1>
            <p className="text-xs sm:text-sm text-slate-300/90 leading-relaxed">
              Starts from a verified <strong>30-event, 10-room, 50-volunteer</strong> plan with{" "}
              <strong className="text-cyan-300">₹5,00,000 remaining</strong>. Processes updates in strict order while
              keeping <strong>5 completed events fixed</strong>, enforcing capacities, staffing, and revised budgets.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <button
              type="button"
              disabled={busy}
              onClick={runOrderedSequence}
              className="flex items-center gap-2 px-4 py-2.5 rounded-2xl bg-gradient-to-r from-cyan-500 via-blue-600 to-violet-600 hover:from-cyan-400 hover:to-violet-500 disabled:opacity-50 text-xs font-bold text-white shadow-lg shadow-blue-600/25 transition-all"
            >
              <Play className="w-3.5 h-3.5 fill-current" />
              {activeLabel === "ordered_sequence" ? "Solving 3 Updates..." : "Run 3 Updates in Order"}
            </button>

            <button
              type="button"
              disabled={busy}
              onClick={runDemoCase}
              className="flex items-center gap-2 px-4 py-2.5 rounded-2xl bg-emerald-500/15 hover:bg-emerald-500/25 border border-emerald-400/40 disabled:opacity-50 text-xs font-bold text-emerald-200 transition-all"
            >
              <Building2 className="w-3.5 h-3.5 text-emerald-400" />
              {activeLabel === "demo_case" ? "Solving Demo Case..." : "Run Demo Case (₹3.5L · 120 vs 220 Seats)"}
            </button>

            <button
              type="button"
              onClick={() => setShowCustomDrawer(!showCustomDrawer)}
              className="flex items-center gap-1.5 px-3.5 py-2.5 rounded-2xl bg-slate-900/90 hover:bg-slate-800 border border-white/[0.1] text-xs font-semibold text-slate-200 transition-all"
            >
              <SlidersHorizontal className="w-3.5 h-3.5 text-cyan-400" />
              Custom Input
            </button>
          </div>
        </div>

        <div className="relative z-10 mt-5 pt-4 border-t border-white/[0.07] grid grid-cols-1 md:grid-cols-3 gap-3">
          <button
            type="button"
            disabled={busy}
            onClick={() => applyUpdate("speaker_cancellation", { event_code: "EVT-014" })}
            className="text-left p-3.5 rounded-2xl bg-slate-950/65 hover:bg-slate-900/90 border border-white/[0.07] hover:border-cyan-400/35 transition-all group"
          >
            <div className="flex items-center justify-between text-xs">
              <span className="font-mono text-[10px] uppercase tracking-wider px-2 py-0.5 rounded bg-rose-500/15 text-rose-300 border border-rose-500/25">
                Update 1 · In Order
              </span>
              <MicOff className="w-4 h-4 text-rose-400 group-hover:scale-110 transition-transform" />
            </div>
            <div className="font-bold text-white text-xs mt-2">1. A Speaker Cancels (EVT-014)</div>
            <div className="text-[11px] text-slate-400 mt-0.5">
              Cancels featured keynote speaker; keeps completed events fixed &amp; frees room/staffing.
            </div>
          </button>

          <button
            type="button"
            disabled={busy}
            onClick={() => applyUpdate("venue_closures", { venue_codes: ["VEN-04", "VEN-08"] })}
            className="text-left p-3.5 rounded-2xl bg-slate-950/65 hover:bg-slate-900/90 border border-white/[0.07] hover:border-amber-400/35 transition-all group"
          >
            <div className="flex items-center justify-between text-xs">
              <span className="font-mono text-[10px] uppercase tracking-wider px-2 py-0.5 rounded bg-amber-500/15 text-amber-300 border border-amber-500/25">
                Update 2 · In Order
              </span>
              <Building2 className="w-4 h-4 text-amber-400 group-hover:scale-110 transition-transform" />
            </div>
            <div className="font-bold text-white text-xs mt-2">2. Two Venues Close (VEN-04 &amp; VEN-08)</div>
            <div className="text-[11px] text-slate-400 mt-0.5">
              200-person workshop loses VEN-08 (250); rejects 120-seat room, moves to 220-seat room.
            </div>
          </button>

          <button
            type="button"
            disabled={busy}
            onClick={() => applyUpdate("sponsor_withdrawal", { sponsor_code: "SPN-01" })}
            className="text-left p-3.5 rounded-2xl bg-slate-950/65 hover:bg-slate-900/90 border border-white/[0.07] hover:border-violet-400/35 transition-all group"
          >
            <div className="flex items-center justify-between text-xs">
              <span className="font-mono text-[10px] uppercase tracking-wider px-2 py-0.5 rounded bg-violet-500/15 text-violet-300 border border-violet-500/25">
                Update 3 · In Order
              </span>
              <TrendingDown className="w-4 h-4 text-violet-400 group-hover:scale-110 transition-transform" />
            </div>
            <div className="font-bold text-white text-xs mt-2">3. Sponsor Withdraws (-30% → ₹3.5L)</div>
            <div className="text-[11px] text-slate-400 mt-0.5">
              Budget drops from ₹5,00,000 to ₹3,50,000; CP-SAT trims low-priority events to fit cap.
            </div>
          </button>
        </div>

        {steps.length > 0 && (
          <div className="relative z-10 mt-4 pt-4 border-t border-white/[0.07] flex items-center gap-2 overflow-x-auto pb-1">
            <span className="text-[11px] font-mono uppercase tracking-wider text-slate-400 shrink-0 mr-1">
              Inspect Step Output:
            </span>
            {steps.map((st, idx) => {
              const isSel = st.version === activeVer;
              return (
                <React.Fragment key={st.version}>
                  {idx > 0 && <ChevronRight className="w-3.5 h-3.5 text-slate-600 shrink-0" />}
                  <button
                    type="button"
                    onClick={() => setSelectedStepVersion(st.version)}
                    className={`shrink-0 px-3 py-1.5 rounded-xl text-xs font-semibold border transition-all flex items-center gap-2 tabular-nums ${
                      isSel
                        ? "bg-cyan-500/20 border-cyan-400 text-white shadow-md shadow-cyan-500/10"
                        : "bg-slate-950/70 border-white/[0.07] text-slate-400 hover:text-slate-200"
                    }`}
                  >
                    <span className="font-mono text-[11px] text-cyan-300">v{st.version}</span>
                    <span className="truncate max-w-[210px]">{st.update_applied?.title || st.label}</span>
                    {st.case_score?.total_score != null && (
                      <span className="px-1.5 py-0.5 rounded bg-emerald-500/15 text-emerald-300 font-mono text-[10px]">
                        {st.case_score.total_score}pt
                      </span>
                    )}
                  </button>
                </React.Fragment>
              );
            })}
          </div>
        )}
      </section>

      {showCustomDrawer && (
        <motion.section
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: "auto" }}
          className="glass-card rounded-3xl p-5 grid grid-cols-1 lg:grid-cols-2 gap-5 text-xs"
        >
          <form onSubmit={handleAddCustomEvent} className="space-y-3">
            <h2 className="text-sm font-bold text-white flex items-center gap-2">
              <Plus className="w-4 h-4 text-cyan-400" /> Add Custom Upcoming Event &amp; Solve CP-SAT
            </h2>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2.5">
              <input value={evCode} onChange={(e) => setEvCode(e.target.value)} placeholder="EVT-031" className="bg-slate-950 border border-white/[0.1] rounded-xl px-3 py-2 text-white font-mono" required />
              <input value={evName} onChange={(e) => setEvName(e.target.value)} placeholder="Event Title *" className="sm:col-span-2 bg-slate-950 border border-white/[0.1] rounded-xl px-3 py-2 text-white" required />
              <select value={evCat} onChange={(e) => setEvCat(e.target.value)} className="bg-slate-950 border border-white/[0.1] rounded-xl px-3 py-2 text-white">
                {["Workshop", "Tech", "Keynote", "Robotics", "Cultural", "Flagship"].map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
              <input type="number" min={10} max={1800} value={evAtt} onChange={(e) => setEvAtt(Number(e.target.value))} title="Attendees" className="bg-slate-950 border border-white/[0.1] rounded-xl px-3 py-2 text-white tabular-nums" required />
              <input type="number" min={1000} max={100000} value={evCost} onChange={(e) => setEvCost(Number(e.target.value))} title="Operating Cost INR" className="bg-slate-950 border border-white/[0.1] rounded-xl px-3 py-2 text-white tabular-nums" required />
              <select value={evPrio} onChange={(e) => setEvPrio(Number(e.target.value))} className="bg-slate-950 border border-white/[0.1] rounded-xl px-3 py-2 text-white">
                {[5, 4, 3, 2, 1].map((p) => <option key={p} value={p}>Priority P{p}</option>)}
              </select>
              <input type="number" min={1} max={8} value={evVols} onChange={(e) => setEvVols(Number(e.target.value))} title="Min Volunteers" className="bg-slate-950 border border-white/[0.1] rounded-xl px-3 py-2 text-white tabular-nums" required />
              <button type="submit" disabled={busy} className="px-4 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white font-bold">Add &amp; Re-Solve</button>
            </div>
          </form>

          <div className="space-y-3 border-t lg:border-t-0 lg:border-l border-white/[0.08] pt-4 lg:pt-0 lg:pl-5">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-bold text-white">Trigger Specific Disruption Update</h2>
              <button onClick={() => setShowCustomDrawer(false)} className="text-slate-400 hover:text-white"><X className="w-4 h-4" /></button>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
              <div className="p-2.5 rounded-xl bg-slate-950/80 border border-white/[0.07] space-y-2">
                <div className="text-[11px] text-slate-400">Cancel Speaker On</div>
                <select value={customSpeakerEv} onChange={(e) => setCustomSpeakerEv(e.target.value)} className="w-full bg-slate-900 border border-white/[0.1] rounded-lg px-2 py-1.5 text-white font-mono">
                  {(state?.schedule || []).filter((r: any) => r.status !== "Completed").map((r: any) => (
                    <option key={r.event_id} value={r.event_id}>{r.event_id} (P{r.priority})</option>
                  ))}
                </select>
                <button type="button" disabled={busy} onClick={() => applyUpdate("speaker_cancellation", { event_code: customSpeakerEv })} className="w-full py-1.5 rounded-lg bg-rose-600/80 hover:bg-rose-500 text-white font-semibold">Apply Cancel</button>
              </div>
              <div className="p-2.5 rounded-xl bg-slate-950/80 border border-white/[0.07] space-y-2">
                <div className="text-[11px] text-slate-400">Close Venue Pair</div>
                <div className="flex gap-1">
                  <select value={customVenue1} onChange={(e) => setCustomVenue1(e.target.value)} className="w-1/2 bg-slate-900 border border-white/[0.1] rounded-lg px-1.5 py-1.5 text-white font-mono text-[11px]">
                    {(state?.venues || []).map((v: any) => <option key={v.code} value={v.code}>{v.code}</option>)}
                  </select>
                  <select value={customVenue2} onChange={(e) => setCustomVenue2(e.target.value)} className="w-1/2 bg-slate-900 border border-white/[0.1] rounded-lg px-1.5 py-1.5 text-white font-mono text-[11px]">
                    {(state?.venues || []).map((v: any) => <option key={v.code} value={v.code}>{v.code}</option>)}
                  </select>
                </div>
                <button type="button" disabled={busy} onClick={() => applyUpdate("venue_closures", { venue_codes: [customVenue1, customVenue2] })} className="w-full py-1.5 rounded-lg bg-amber-600/80 hover:bg-amber-500 text-white font-semibold">Close Rooms</button>
              </div>
              <div className="p-2.5 rounded-xl bg-slate-950/80 border border-white/[0.07] space-y-2">
                <div className="text-[11px] text-slate-400">Set Revised Budget (₹)</div>
                <input type="number" min={100000} max={500000} step={10000} value={customTargetBudget} onChange={(e) => setCustomTargetBudget(Number(e.target.value))} className="w-full bg-slate-900 border border-white/[0.1] rounded-lg px-2 py-1.5 text-white font-mono" />
                <button type="button" disabled={busy} onClick={() => applyUpdate("budget_drop", { target_budget_inr: customTargetBudget })} className="w-full py-1.5 rounded-lg bg-violet-600/80 hover:bg-violet-500 text-white font-semibold">Revise Budget</button>
              </div>
            </div>
          </div>
        </motion.section>
      )}

      {/* 2. Signature Graphic — Demo Case 200-Person Workshop Room Evaluation (120 vs 220 Seats) */}
      {spotlight?.event_id && (
        <section className="glass-card rounded-3xl p-5 border border-cyan-500/20">
          <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
            <div>
              <div className="text-[11px] font-mono uppercase tracking-wider text-cyan-300">
                Capacity Constraint Spotlight · 200-Person Workshop ({spotlight.event_id})
              </div>
              <h2 className="text-base font-bold text-white mt-0.5">
                {spotlight.event_name} — Replacement Room Decision Graphic (120 vs 220 Seats)
              </h2>
            </div>
            <span
              className={`px-3 py-1 rounded-full text-xs font-mono font-bold border ${
                wsRowInActive?.room_id === "VEN-09"
                  ? "bg-emerald-500/15 border-emerald-400/40 text-emerald-300"
                  : "bg-blue-500/15 border-blue-400/35 text-cyan-200"
              }`}
            >
              Active Placement: {wsRowInActive?.room_id || "Cancelled"} ({wsRowInActive?.room_capacity || 0} seats) · {wsRowInActive?.slot}
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-3.5 text-xs">
            <div className={`p-4 rounded-2xl border ${spotlight.original_room_closed ? "bg-rose-950/25 border-rose-500/35" : "bg-slate-950/70 border-cyan-500/30"}`}>
              <div className="flex items-center justify-between">
                <span className="font-mono font-bold text-slate-200">VEN-08 · Original Room</span>
                <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-bold uppercase ${spotlight.original_room_closed ? "bg-rose-500/20 text-rose-300" : "bg-emerald-500/20 text-emerald-300"}`}>
                  {spotlight.original_room_closed ? "ROOM LOST (CLOSED)" : "ACTIVE BASELINE"}
                </span>
              </div>
              <div className="text-sm font-bold text-white mt-1.5">Heritage Workshop Hall</div>
              <div className="mt-2.5 space-y-1">
                <div className="flex justify-between text-[11px] text-slate-300 tabular-nums">
                  <span>Demand: 200 attendees</span><span>Capacity: 250 seats</span>
                </div>
                <div className="h-2 rounded-full bg-slate-900 overflow-hidden">
                  <div className={`h-full rounded-full ${spotlight.original_room_closed ? "bg-rose-500/60" : "bg-cyan-400"}`} style={{ width: "80%" }} />
                </div>
              </div>
              <div className="text-[11px] text-slate-400 mt-2">
                {spotlight.original_room_closed ? "Unavailable — closed during update; 200-seat workshop must relocate." : "Baseline room in Starting Plan v1 (₹2,000 room operating cost)."}
              </div>
            </div>

            <div className="p-4 rounded-2xl bg-rose-950/20 border border-rose-500/30">
              <div className="flex items-center justify-between">
                <span className="font-mono font-bold text-rose-200">VEN-10 · 120-Seat Option</span>
                <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-rose-500/20 text-rose-300 flex items-center gap-1">
                  <XCircle className="w-3 h-3" /> REJECTED (120 &lt; 200)
                </span>
              </div>
              <div className="text-sm font-bold text-white mt-1.5">Founders Compact Seminar Room</div>
              <div className="mt-2.5 space-y-1">
                <div className="flex justify-between text-[11px] text-rose-200 tabular-nums">
                  <span>Demand: 200 attendees</span><span>Capacity: 120 seats (-80 deficit)</span>
                </div>
                <div className="h-2 rounded-full bg-slate-900 overflow-hidden">
                  <div className="h-full bg-rose-500 rounded-full" style={{ width: "100%" }} />
                </div>
              </div>
              <div className="text-[11px] text-rose-200/80 mt-2">
                Smaller 120-seat room alone cannot serve 200 people (0 completion credit if used).
              </div>
            </div>

            <div className={`p-4 rounded-2xl border ${wsRowInActive?.room_id === "VEN-09" ? "bg-emerald-950/30 border-emerald-400/50 shadow-lg shadow-emerald-500/10" : "bg-slate-950/70 border-emerald-500/25"}`}>
              <div className="flex items-center justify-between">
                <span className="font-mono font-bold text-emerald-200">VEN-09 · 220-Seat Option</span>
                <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-emerald-500/20 text-emerald-300 flex items-center gap-1">
                  <CheckCircle2 className="w-3 h-3" />
                  {wsRowInActive?.room_id === "VEN-09" ? "SELECTED BY CP-SAT" : "FEASIBLE STANDBY (220 ≥ 200)"}
                </span>
              </div>
              <div className="text-sm font-bold text-white mt-1.5">Nexus Innovation Studio</div>
              <div className="mt-2.5 space-y-1">
                <div className="flex justify-between text-[11px] text-emerald-200 tabular-nums">
                  <span>Demand: 200 attendees</span><span>Capacity: 220 seats (90.9% fit)</span>
                </div>
                <div className="h-2 rounded-full bg-slate-900 overflow-hidden">
                  <div className="h-full bg-emerald-400 rounded-full" style={{ width: "90.9%" }} />
                </div>
              </div>
              <div className="text-[11px] text-slate-300 mt-2">
                Affordable within revised ₹3.5L budget, open at slot, and staffed with 2 skilled volunteers.
              </div>
            </div>
          </div>
        </section>
      )}

      {/* 3. Five Required Output KPI Cards */}
      <section className="grid grid-cols-2 lg:grid-cols-5 gap-3.5 tabular-nums">
        <div className="glass-card rounded-2xl p-4">
          <div className="text-[11px] text-slate-400 font-medium">Credited Feasible Events</div>
          <div className="text-2xl font-extrabold text-white mt-1">
            {counts.credited} <span className="text-sm font-normal text-slate-400">/ {scheduleRows.length}</span>
          </div>
          <div className="text-[11px] text-emerald-300 mt-1 flex items-center gap-1">
            <Lock className="w-3 h-3" /> {counts.completed} Fixed · {counts.moved} Moved · {counts.cancelled} Cancelled
          </div>
        </div>

        <div className="glass-card rounded-2xl p-4">
          <div className="text-[11px] text-slate-400 font-medium">Revised Budget Ceiling</div>
          <div className="text-2xl font-extrabold text-cyan-300 mt-1">{formatINR(financials.available_budget_inr)}</div>
          <div className="text-[11px] text-slate-400 mt-1">
            {financials.budget_delta_inr ? `Delta: ${formatINR(financials.budget_delta_inr)}` : "Starting operational ceiling"}
          </div>
        </div>

        <div className="glass-card rounded-2xl p-4">
          <div className="text-[11px] text-slate-400 font-medium">Total Upcoming Spend</div>
          <div className="text-2xl font-extrabold text-white mt-1">{formatINR(financials.total_spend_inr)}</div>
          <div className="text-[11px] text-slate-400 mt-1">Exact sum of active Event + Room costs</div>
        </div>

        <div className="glass-card rounded-2xl p-4">
          <div className="text-[11px] text-slate-400 font-medium">Remaining Funds</div>
          <div className="text-2xl font-extrabold text-emerald-300 mt-1">{formatINR(financials.remaining_funds_inr)}</div>
          <div className="text-[11px] text-slate-400 mt-1 flex items-center gap-1">
            <Wallet className="w-3 h-3 text-emerald-400" /> Ceiling − Total Spend verified
          </div>
        </div>

        <button type="button" onClick={() => setShowUnassigned(!showUnassigned)} className="glass-card rounded-2xl p-4 text-left hover:border-cyan-400/40 transition-all">
          <div className="flex items-center justify-between text-[11px] text-slate-400 font-medium">
            <span>Unassigned Volunteers</span><span className="text-cyan-300 underline">Inspect</span>
          </div>
          <div className="text-2xl font-extrabold text-amber-300 mt-1">
            {unassignedCount} <span className="text-sm font-normal text-slate-400">of 50</span>
          </div>
          <div className="text-[11px] text-slate-400 mt-1 flex items-center gap-1">
            <UserCheck className="w-3 h-3 text-cyan-400" /> {assignedCount} assigned to upcoming shifts
          </div>
        </button>
      </section>

      {showUnassigned && (
        <section className="glass-card rounded-2xl p-4 space-y-2.5 text-xs">
          <div className="flex items-center justify-between">
            <h3 className="font-bold text-white flex items-center gap-2">
              <UserMinus className="w-4 h-4 text-amber-400" />
              Unassigned Available Volunteers in v{activeVer} ({unassignedVols.length} Standby)
            </h3>
            <button onClick={() => setShowUnassigned(false)} className="text-slate-400 hover:text-white"><X className="w-4 h-4" /></button>
          </div>
          {unassignedVols.length === 0 ? (
            <p className="text-slate-400">All 50 available volunteers are assigned to upcoming shifts.</p>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2">
              {unassignedVols.map((v: any) => (
                <div key={v.code} className="p-2.5 rounded-xl bg-slate-950/80 border border-white/[0.07]">
                  <div className="flex items-center justify-between">
                    <span className="font-mono font-bold text-amber-300">{v.code}</span>
                    <span className="text-[10px] text-slate-400">{v.department}</span>
                  </div>
                  <div className="font-semibold text-white mt-0.5">{v.name}</div>
                  <div className="flex flex-wrap gap-1 mt-1.5">
                    {(v.skills || []).map((sk: string) => (
                      <span key={sk} className="px-1.5 py-0.5 rounded bg-slate-900 text-cyan-300 text-[10px]">{sk}</span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      )}

      {/* 4. Revised Schedule Table + Change Log with Reasons */}
      <section className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        <div className="xl:col-span-8 glass-panel rounded-3xl p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-base font-bold text-white">Revised Schedule — Step v{activeVer} ({filteredSchedule.length} Events)</h2>
              <p className="text-xs text-slate-400">Event IDs, slots, rooms, minimum staffing, operational status, and verified costs.</p>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <div className="relative">
                <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search ID, event, room..." className="bg-slate-950/90 border border-white/[0.09] rounded-xl pl-8 pr-3 py-1.5 text-xs text-white focus:outline-none focus:border-cyan-400 w-48" />
              </div>
              <div className="flex items-center gap-1 p-1 rounded-xl bg-slate-950/80 border border-white/[0.07] text-[11px]">
                {["ALL", "Completed", "Scheduled", "Moved", "Cancelled"].map((st) => (
                  <button key={st} type="button" onClick={() => setStatusFilter(st)} className={`px-2.5 py-1 rounded-lg font-semibold transition-colors ${statusFilter === st ? "bg-cyan-500/20 text-cyan-200 border border-cyan-400/30" : "text-slate-400 hover:text-white"}`}>{st}</button>
                ))}
              </div>
            </div>
          </div>

          <div className="overflow-x-auto max-h-[600px] overflow-y-auto rounded-2xl border border-white/[0.06]">
            <table className="w-full text-left border-collapse text-xs tabular-nums">
              <thead className="sticky top-0 z-10 bg-[#070f23] text-[11px] uppercase tracking-wider text-slate-400 border-b border-white/[0.08]">
                <tr>
                  <th className="py-3 px-3">Event ID</th>
                  <th className="py-3 px-3">Slot</th>
                  <th className="py-3 px-3">Room (Cap)</th>
                  <th className="py-3 px-3">Staffing</th>
                  <th className="py-3 px-3">Status</th>
                  <th className="py-3 px-3 text-right">Cost</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-white/[0.05]">
                {filteredSchedule.map((r) => (
                  <tr key={r.event_id} className="hover:bg-white/[0.025] transition-colors">
                    <td className="py-3 px-3 align-top">
                      <div className="flex items-center gap-1.5">
                        <span className="font-mono font-bold text-cyan-300">{r.event_id}</span>
                        <span className="px-1.5 py-0.5 rounded bg-slate-800 text-[10px] font-mono text-slate-300">P{r.priority}</span>
                      </div>
                      <div className="font-semibold text-white mt-0.5">{r.name}</div>
                      <div className="text-[11px] text-slate-400">{r.attendees} attendees</div>
                    </td>
                    <td className="py-3 px-3 align-top font-mono text-[11px]">
                      <div className="text-slate-100">{r.slot}</div>
                      {r.moved_slot && r.baseline_slot && <div className="text-[10px] text-amber-300 mt-0.5">was {r.baseline_slot}</div>}
                    </td>
                    <td className="py-3 px-3 align-top">
                      {r.room_id ? (
                        <>
                          <div className="font-semibold text-slate-100"><span className="font-mono text-cyan-300">{r.room_id}</span> · {r.room_capacity} seats</div>
                          <div className="text-[11px] text-slate-400 truncate max-w-[170px]">{r.room_name}</div>
                          {r.moved_room && r.baseline_room_id && <div className="text-[10px] text-amber-300 font-mono mt-0.5">from {r.baseline_room_id}</div>}
                        </>
                      ) : <span className="text-rose-400 font-mono">—</span>}
                    </td>
                    <td className="py-3 px-3 align-top">
                      {r.status === "Cancelled" ? <span className="text-slate-500">Released</span> : (
                        <>
                          <div className="font-mono font-semibold text-slate-200">{r.staffing?.assigned_count}/{r.staffing?.required_count} vols</div>
                          <div className="text-[10px] font-mono text-slate-400 truncate max-w-[130px]" title={(r.staffing?.volunteers || []).join(", ")}>{(r.staffing?.volunteers || []).join(", ")}</div>
                        </>
                      )}
                    </td>
                    <td className="py-3 px-3 align-top">
                      <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold uppercase border ${
                        r.status === "Completed" ? "bg-emerald-500/15 text-emerald-300 border-emerald-400/30"
                        : r.status === "Moved" ? "bg-amber-500/15 text-amber-300 border-amber-400/30"
                        : r.status === "Cancelled" ? "bg-rose-500/15 text-rose-300 border-rose-400/30"
                        : "bg-blue-500/15 text-cyan-200 border-cyan-400/25"
                      }`}>
                        {r.status === "Completed" && <Lock className="w-2.5 h-2.5" />}{r.status}
                      </span>
                      {r.requirements_met && <div className="text-[10px] text-emerald-400 mt-1 flex items-center gap-1"><CheckCircle2 className="w-3 h-3" /> Credited</div>}
                    </td>
                    <td className="py-3 px-3 align-top text-right font-mono">
                      {r.status === "Completed" ? (
                        <div><div className="text-emerald-300 font-semibold">Fixed (₹0)</div><div className="text-[10px] text-slate-500">Paid pre-clock</div></div>
                      ) : r.status === "Cancelled" ? <span className="text-slate-500">₹0</span> : (
                        <div><div className="font-bold text-white">{formatINR(r.total_cost_inr)}</div><div className="text-[10px] text-slate-400">{formatINR(r.event_cost_inr)} + {formatINR(r.room_cost_inr)}</div></div>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="xl:col-span-4 glass-panel rounded-3xl p-5 space-y-4 flex flex-col">
          <div>
            <div className="flex items-center justify-between">
              <h2 className="text-base font-bold text-white">Change Log &amp; Reasons</h2>
              <span className="px-2 py-0.5 rounded-md bg-violet-500/15 border border-violet-400/30 font-mono text-[11px] text-violet-200">{changeLog.length} Diff(s) in v{activeVer}</span>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              {activeStep?.update_applied?.summary || "Starting plan baseline — trigger an update above to inspect exact diffs and reasons."}
            </p>
          </div>

          {activeStep?.update_applied?.impact && (
            <div className="p-3.5 rounded-2xl bg-slate-950/80 border border-white/[0.07] grid grid-cols-3 gap-2 text-center text-xs tabular-nums">
              <div><div className="text-[10px] text-slate-400 uppercase">Moved Room</div><div className="text-base font-extrabold text-amber-300 mt-0.5">{activeStep.update_applied.impact.events_moved_room}</div></div>
              <div><div className="text-[10px] text-slate-400 uppercase">Shifted Slot</div><div className="text-base font-extrabold text-cyan-300 mt-0.5">{activeStep.update_applied.impact.events_rescheduled_slot}</div></div>
              <div><div className="text-[10px] text-slate-400 uppercase">Cancelled</div><div className="text-base font-extrabold text-rose-300 mt-0.5">{activeStep.update_applied.impact.events_cancelled_this_step}</div></div>
            </div>
          )}

          <div className="flex-1 space-y-2.5 max-h-[510px] overflow-y-auto pr-1">
            {changeLog.length === 0 ? (
              <div className="p-6 rounded-2xl bg-slate-950/50 border border-dashed border-white/[0.08] text-center text-xs text-slate-400 space-y-2">
                <CheckCircle2 className="w-7 h-7 text-emerald-400 mx-auto" />
                <div className="font-semibold text-slate-200">Zero Disrupted Events in This Step</div>
                <p>All 30/30 events are feasibly placed in Starting Plan v1. Run the 3 Ordered Updates or Demo Case above to see live rescheduling.</p>
              </div>
            ) : (
              changeLog.map((c: any) => (
                <div key={`${c.event_id}-${c.action}`} className="p-3.5 rounded-2xl bg-slate-950/80 border border-white/[0.08] space-y-2 text-xs">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono font-bold text-cyan-300">{c.event_id} <span className="text-slate-400 font-normal">· {c.attendees}p · P{c.priority}</span></span>
                    <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-bold uppercase ${c.action === "CANCELLED" ? "bg-rose-500/20 text-rose-300" : "bg-amber-500/20 text-amber-300"}`}>{c.action.replace(/_/g, " ")}</span>
                  </div>
                  <div className="font-semibold text-white">{c.event_name}</div>
                  <div className="p-2 rounded-xl bg-slate-900/90 border border-white/[0.05] font-mono text-[11px] space-y-1">
                    <div className="flex items-center gap-1.5 text-slate-300">
                      <span className="text-slate-500">Room:</span>
                      <span className="line-through text-slate-400">{c.from_room}</span>
                      <ArrowRight className="w-3 h-3 text-cyan-400 shrink-0" />
                      <span className={c.action === "CANCELLED" ? "text-rose-300 font-bold" : "text-emerald-300 font-bold"}>{c.to_room}</span>
                    </div>
                    <div className="flex items-center justify-between text-[10px] text-slate-400">
                      <span>Slot: {c.from_slot} → {c.to_slot}</span>
                      <span className={c.cost_delta_inr <= 0 ? "text-emerald-300" : "text-amber-300"}>{c.cost_delta_inr > 0 ? "+" : ""}{formatINR(c.cost_delta_inr)}</span>
                    </div>
                  </div>
                  <p className="text-[11px] text-slate-300 leading-relaxed">{c.reason}</p>
                </div>
              ))
            )}
          </div>
        </div>
      </section>
    </div>
  );
}
