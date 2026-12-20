"use client";

import React, { useMemo, useState } from "react";
import { motion } from "framer-motion";
import {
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
  Upload,
  UserMinus,
  Wallet,
  X,
  XCircle,
} from "lucide-react";
import { usePlanner } from "@/hooks/usePlanner";
import { formatINR } from "@/services/api";
import DatasetImportModal from "@/components/pipeline/DatasetImportModal";
import AddEventModal from "@/components/pipeline/AddEventModal";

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
    importDataset,
    addEvent,
  } = usePlanner();

  const [statusFilter, setStatusFilter] = useState<string>("ALL");
  const [query, setQuery] = useState<string>("");
  const [showUnassigned, setShowUnassigned] = useState<boolean>(false);
  const [showCustomDrawer, setShowCustomDrawer] = useState<boolean>(false);
  const [showImportModal, setShowImportModal] = useState<boolean>(false);
  const [showAddEventModal, setShowAddEventModal] = useState<boolean>(false);

  const [evCode, setEvCode] = useState("EVT-031");
  const [evName, setEvName] = useState("");
  const [evCat, setEvCat] = useState("Workshop");
  const [evPrio, setEvPrio] = useState(4);
  const [evAtt, setEvAtt] = useState(180);
  const [evCost, setEvCost] = useState(7500);
  const [evVols, setEvVols] = useState(2);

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
  const unassignedVols: any[] =
    activeStep?.workforce_summary?.unassigned_volunteers || state?.workforce?.unassigned_volunteers || [];
  const assignedCount =
    activeStep?.workforce_summary?.assigned_upcoming_count ?? state?.workforce?.assigned_upcoming_count ?? 0;
  const unassignedCount =
    activeStep?.workforce_summary?.unassigned_upcoming_count ?? state?.workforce?.unassigned_upcoming_count ?? 0;

  const spotlight = state?.workshop_spotlight;
  const wsRowInActive = scheduleRows.find((r) => r.event_id === "EVT-016");

  const changedMap = useMemo(() => {
    const m = new Map<string, any>();
    for (const c of changeLog) m.set(c.event_id, c);
    return m;
  }, [changeLog]);

  const filteredSchedule = useMemo(() => {
    return scheduleRows.filter((r) => {
      const matchSt =
        statusFilter === "ALL" ||
        (statusFilter === "CHANGED" ? changedMap.has(r.event_id) : r.status === statusFilter);
      const q = query.trim().toLowerCase();
      const matchQ =
        !q ||
        r.event_id.toLowerCase().includes(q) ||
        r.name.toLowerCase().includes(q) ||
        String(r.room_name || "").toLowerCase().includes(q) ||
        String(r.room_id || "").toLowerCase().includes(q);
      return matchSt && matchQ;
    });
  }, [scheduleRows, statusFilter, query, changedMap]);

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
        <div className="h-44 rounded-3xl bg-indigo-900/20 border border-indigo-200" />
        <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
          {Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="h-24 rounded-2xl bg-white border border-slate-200" />
          ))}
        </div>
        <div className="h-96 rounded-3xl bg-white border border-slate-200" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* 1. Jewel-Toned Royal Indigo Hero Banner — Contrasts Dramatically Against Sky-Pearl Canvas */}
      <section className="hero-jewel rounded-3xl p-5 sm:p-7 text-white relative overflow-hidden">
        <div className="absolute -top-24 -right-16 w-80 h-80 rounded-full bg-cyan-400/20 blur-3xl pointer-events-none" />
        <div className="absolute -bottom-24 -left-16 w-80 h-80 rounded-full bg-fuchsia-400/20 blur-3xl pointer-events-none" />

        <div className="relative z-10 flex flex-col xl:flex-row xl:items-center justify-between gap-5">
          <div className="space-y-2 max-w-2xl">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/15 border border-white/25 text-[11px] font-mono font-bold text-cyan-200 backdrop-blur-md">
              <Sparkles className="w-3.5 h-3.5 text-cyan-300" /> GOOGLE OR-TOOLS CP-SAT · DYNAMIC FESTIVAL PLANNER
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white">
              Sequential Disruption &amp; Rescheduling Pipeline
            </h1>
            <p className="text-xs sm:text-sm text-indigo-100/95 leading-relaxed">
              Starts from a verified <strong>30-event, 10-room, 50-volunteer</strong> plan with{" "}
              <strong className="text-amber-300">₹5,00,000 remaining</strong>. Processes updates in strict order while
              keeping <strong>5 completed events fixed</strong>, enforcing capacities, staffing, and revised budgets.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            <button
              type="button"
              disabled={busy}
              onClick={runOrderedSequence}
              className="flex items-center gap-2 px-4 py-2.5 rounded-2xl bg-white hover:bg-indigo-50 disabled:opacity-50 text-xs font-extrabold text-indigo-950 shadow-lg shadow-black/20 transition-all"
            >
              <Play className="w-3.5 h-3.5 fill-indigo-600 text-indigo-600" />
              {activeLabel === "ordered_sequence" ? "Solving 3 Updates..." : "Run 3 Updates in Order"}
            </button>

            <button
              type="button"
              disabled={busy}
              onClick={() => runDemoCase("room_220")}
              className="flex items-center gap-2 px-4 py-2.5 rounded-2xl bg-emerald-400 hover:bg-emerald-300 disabled:opacity-50 text-xs font-extrabold text-slate-950 shadow-lg shadow-emerald-950/25 transition-all"
            >
              <Building2 className="w-3.5 h-3.5 text-slate-950" />
              {activeLabel?.startsWith("demo_case") ? "Solving Demo Case..." : "Run Demo Case (₹3.5L · 120 vs 220 Seats)"}
            </button>

            <button
              type="button"
              onClick={() => setShowAddEventModal(true)}
              className="flex items-center gap-1.5 px-3.5 py-2.5 rounded-2xl bg-cyan-300 hover:bg-cyan-200 text-xs font-extrabold text-slate-950 shadow-md transition-all"
            >
              <Plus className="w-3.5 h-3.5 text-slate-950" />
              Add Event
            </button>

            <button
              type="button"
              onClick={() => setShowImportModal(true)}
              className="flex items-center gap-1.5 px-3.5 py-2.5 rounded-2xl bg-amber-300 hover:bg-amber-200 text-xs font-extrabold text-slate-950 shadow-md transition-all"
            >
              <Upload className="w-3.5 h-3.5 text-slate-950" />
              Import JSON
            </button>

            <button
              type="button"
              onClick={() => setShowCustomDrawer(!showCustomDrawer)}
              className="flex items-center gap-1.5 px-3.5 py-2.5 rounded-2xl bg-white/15 hover:bg-white/25 border border-white/25 text-xs font-bold text-white backdrop-blur-md transition-all"
            >
              <SlidersHorizontal className="w-3.5 h-3.5 text-cyan-200" />
              Custom Input
            </button>
          </div>
        </div>

        {/* 3 Distinct Color-Coded Update Cards Inside Hero */}
        <div className="relative z-10 mt-6 pt-5 border-t border-white/15 grid grid-cols-1 md:grid-cols-3 gap-3.5">
          <button
            type="button"
            disabled={busy}
            onClick={() => applyUpdate("speaker_cancellation", { event_code: "EVT-014" })}
            className="text-left p-4 rounded-2xl bg-white/95 hover:bg-white text-slate-900 border-l-4 border-l-rose-500 shadow-lg shadow-indigo-950/20 transition-all group"
          >
            <div className="flex items-center justify-between text-xs">
              <span className="font-mono text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-md bg-rose-100 text-rose-700 border border-rose-200">
                Update 1 · In Order
              </span>
              <MicOff className="w-4 h-4 text-rose-600 group-hover:scale-110 transition-transform" />
            </div>
            <div className="font-extrabold text-slate-900 text-xs mt-2">1. A Speaker Cancels (EVT-014)</div>
            <div className="text-[11px] text-slate-600 mt-0.5">
              Cancels featured keynote speaker; keeps completed events fixed &amp; frees room/staffing.
            </div>
          </button>

          <button
            type="button"
            disabled={busy}
            onClick={() => applyUpdate("venue_closures", { venue_codes: ["VEN-04", "VEN-08"] })}
            className="text-left p-4 rounded-2xl bg-white/95 hover:bg-white text-slate-900 border-l-4 border-l-amber-500 shadow-lg shadow-indigo-950/20 transition-all group"
          >
            <div className="flex items-center justify-between text-xs">
              <span className="font-mono text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-md bg-amber-100 text-amber-800 border border-amber-200">
                Update 2 · In Order
              </span>
              <Building2 className="w-4 h-4 text-amber-600 group-hover:scale-110 transition-transform" />
            </div>
            <div className="font-extrabold text-slate-900 text-xs mt-2">2. Two Venues Close (VEN-04 &amp; VEN-08)</div>
            <div className="text-[11px] text-slate-600 mt-0.5">
              200-person workshop loses VEN-08 (250); rejects 120-seat room, moves to 220-seat room.
            </div>
          </button>

          <button
            type="button"
            disabled={busy}
            onClick={() => applyUpdate("sponsor_withdrawal", { sponsor_code: "SPN-01" })}
            className="text-left p-4 rounded-2xl bg-white/95 hover:bg-white text-slate-900 border-l-4 border-l-violet-600 shadow-lg shadow-indigo-950/20 transition-all group"
          >
            <div className="flex items-center justify-between text-xs">
              <span className="font-mono text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-md bg-violet-100 text-violet-800 border border-violet-200">
                Update 3 · In Order
              </span>
              <TrendingDown className="w-4 h-4 text-violet-600 group-hover:scale-110 transition-transform" />
            </div>
            <div className="font-extrabold text-slate-900 text-xs mt-2">3. Sponsor Withdraws (-30% → ₹3.5L)</div>
            <div className="text-[11px] text-slate-600 mt-0.5">
              Budget drops from ₹5,00,000 to ₹3,50,000; CP-SAT trims low-priority events to fit cap.
            </div>
          </button>
        </div>

        {/* Version Stepper Inside Hero */}
        {steps.length > 0 && (
          <div className="relative z-10 mt-5 pt-4 border-t border-white/15 flex items-center gap-2 overflow-x-auto pb-1">
            <span className="text-[11px] font-mono uppercase tracking-wider text-indigo-200 shrink-0 mr-1">
              Inspect Step Output:
            </span>
            {steps.map((st, idx) => {
              const isSel = st.version === activeVer;
              return (
                <React.Fragment key={st.version}>
                  {idx > 0 && <ChevronRight className="w-3.5 h-3.5 text-indigo-300 shrink-0" />}
                  <button
                    type="button"
                    onClick={() => setSelectedStepVersion(st.version)}
                    className={`shrink-0 px-3 py-1.5 rounded-xl text-xs font-bold border transition-all flex items-center gap-2 tabular-nums ${
                      isSel
                        ? "bg-white text-indigo-950 border-white shadow-md"
                        : "bg-indigo-950/45 border-white/20 text-indigo-100 hover:bg-indigo-900/60"
                    }`}
                  >
                    <span className={`font-mono text-[11px] ${isSel ? "text-indigo-600" : "text-cyan-300"}`}>v{st.version}</span>
                    <span className="truncate max-w-[210px]">{st.update_applied?.title || st.label}</span>
                    {st.case_score?.total_score != null && (
                      <span className={`px-1.5 py-0.5 rounded font-mono text-[10px] ${isSel ? "bg-emerald-100 text-emerald-800" : "bg-emerald-500/20 text-emerald-200"}`}>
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

      {/* Custom Input Drawer */}
      {showCustomDrawer && (
        <motion.section
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: "auto" }}
          className="surface-panel rounded-3xl p-5 grid grid-cols-1 lg:grid-cols-2 gap-5 text-xs"
        >
          <form onSubmit={handleAddCustomEvent} className="space-y-3">
            <h2 className="text-sm font-extrabold text-slate-900 flex items-center gap-2">
              <Plus className="w-4 h-4 text-indigo-600" /> Add Custom Upcoming Event &amp; Solve CP-SAT
            </h2>
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-2.5">
              <input value={evCode} onChange={(e) => setEvCode(e.target.value)} placeholder="EVT-031" className="bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 font-mono" required />
              <input value={evName} onChange={(e) => setEvName(e.target.value)} placeholder="Event Title *" className="sm:col-span-2 bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900" required />
              <select value={evCat} onChange={(e) => setEvCat(e.target.value)} className="bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900">
                {["Workshop", "Tech", "Keynote", "Robotics", "Cultural", "Flagship"].map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
              <input type="number" min={10} max={1800} value={evAtt} onChange={(e) => setEvAtt(Number(e.target.value))} title="Attendees" className="bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 tabular-nums" required />
              <input type="number" min={1000} max={100000} value={evCost} onChange={(e) => setEvCost(Number(e.target.value))} title="Operating Cost INR" className="bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 tabular-nums" required />
              <select value={evPrio} onChange={(e) => setEvPrio(Number(e.target.value))} className="bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900">
                {[5, 4, 3, 2, 1].map((p) => <option key={p} value={p}>Priority P{p}</option>)}
              </select>
              <input type="number" min={1} max={8} value={evVols} onChange={(e) => setEvVols(Number(e.target.value))} title="Min Volunteers" className="bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 tabular-nums" required />
              <button type="submit" disabled={busy} className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-bold">Add &amp; Re-Solve</button>
            </div>
          </form>

          <div className="space-y-3 border-t lg:border-t-0 lg:border-l border-slate-200 pt-4 lg:pt-0 lg:pl-5">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-extrabold text-slate-900">Trigger Specific Disruption Update</h2>
              <button onClick={() => setShowCustomDrawer(false)} className="text-slate-400 hover:text-slate-800"><X className="w-4 h-4" /></button>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5">
              <div className="p-3 rounded-xl surface-well space-y-2">
                <div className="text-[11px] font-semibold text-slate-600">Cancel Speaker On</div>
                <select value={customSpeakerEv} onChange={(e) => setCustomSpeakerEv(e.target.value)} className="w-full bg-white border border-slate-300 rounded-lg px-2 py-1.5 text-slate-900 font-mono">
                  {(state?.schedule || []).filter((r: any) => r.status !== "Completed").map((r: any) => (
                    <option key={r.event_id} value={r.event_id}>{r.event_id} (P{r.priority})</option>
                  ))}
                </select>
                <button type="button" disabled={busy} onClick={() => applyUpdate("speaker_cancellation", { event_code: customSpeakerEv })} className="w-full py-1.5 rounded-lg bg-rose-600 hover:bg-rose-500 text-white font-bold">Apply Cancel</button>
              </div>
              <div className="p-3 rounded-xl surface-well space-y-2">
                <div className="text-[11px] font-semibold text-slate-600">Close Venue Pair</div>
                <div className="flex gap-1">
                  <select value={customVenue1} onChange={(e) => setCustomVenue1(e.target.value)} className="w-1/2 bg-white border border-slate-300 rounded-lg px-1.5 py-1.5 text-slate-900 font-mono text-[11px]">
                    {(state?.venues || []).map((v: any) => <option key={v.code} value={v.code}>{v.code}</option>)}
                  </select>
                  <select value={customVenue2} onChange={(e) => setCustomVenue2(e.target.value)} className="w-1/2 bg-white border border-slate-300 rounded-lg px-1.5 py-1.5 text-slate-900 font-mono text-[11px]">
                    {(state?.venues || []).map((v: any) => <option key={v.code} value={v.code}>{v.code}</option>)}
                  </select>
                </div>
                <button type="button" disabled={busy} onClick={() => applyUpdate("venue_closures", { venue_codes: [customVenue1, customVenue2] })} className="w-full py-1.5 rounded-lg bg-amber-500 hover:bg-amber-600 text-white font-bold">Close Rooms</button>
              </div>
              <div className="p-3 rounded-xl surface-well space-y-2">
                <div className="text-[11px] font-semibold text-slate-600">Set Revised Budget (₹)</div>
                <input type="number" min={100000} max={500000} step={10000} value={customTargetBudget} onChange={(e) => setCustomTargetBudget(Number(e.target.value))} className="w-full bg-white border border-slate-300 rounded-lg px-2 py-1.5 text-slate-900 font-mono" />
                <button type="button" disabled={busy} onClick={() => applyUpdate("budget_drop", { target_budget_inr: customTargetBudget })} className="w-full py-1.5 rounded-lg bg-violet-600 hover:bg-violet-500 text-white font-bold">Revise Budget</button>
              </div>
            </div>
          </div>
        </motion.section>
      )}

      {/* 2. Signature Graphic — Demo Case 200-Person Workshop Room Evaluation (120 vs 220 Seats) */}
      {spotlight?.event_id && (
        <section className="surface-panel rounded-3xl p-5 sm:p-6">
          <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
            <div>
              <div className="text-[11px] font-mono font-bold uppercase tracking-wider text-indigo-600">
                Capacity Constraint Spotlight · 200-Person Workshop ({spotlight.event_id})
              </div>
              <h2 className="text-base sm:text-lg font-extrabold text-slate-900 mt-0.5">
                {spotlight.event_name} — Replacement Room Decision Graphic (120 vs 220 Seats)
              </h2>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <span
                className={`px-3.5 py-1.5 rounded-full text-xs font-mono font-bold border ${
                  wsRowInActive?.status === "Cancelled"
                    ? "bg-rose-50 border-rose-400 text-rose-800"
                    : wsRowInActive?.room_id === "VEN-09"
                    ? "bg-emerald-50 border-emerald-400 text-emerald-800"
                    : "bg-indigo-50 border-indigo-300 text-indigo-800"
                }`}
              >
                Active Placement: {wsRowInActive?.room_id || "Cancelled"} ({wsRowInActive?.room_capacity || 0} seats) · {wsRowInActive?.slot}
              </span>
            </div>
          </div>

          <div className="mb-4 p-3 rounded-2xl surface-well flex flex-wrap items-center justify-between gap-2 text-xs">
            <span className="font-bold text-slate-700">
              Test All 3 Demo Case Decision Branches (₹3.5L Budget + VEN-08 Lost):
            </span>
            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                disabled={busy}
                onClick={() => runDemoCase("room_220")}
                className="px-3 py-1.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white font-bold shadow-sm transition-colors"
              >
                Branch A: 220-Seat Free → Use VEN-09
              </button>
              <button
                type="button"
                disabled={busy}
                onClick={() => runDemoCase("shift_slot")}
                className="px-3 py-1.5 rounded-xl bg-amber-500 hover:bg-amber-600 disabled:opacity-50 text-white font-bold shadow-sm transition-colors"
              >
                Branch B: 220-Seat Busy → Shift Slot
              </button>
              <button
                type="button"
                disabled={busy}
                onClick={() => runDemoCase("cancel")}
                className="px-3 py-1.5 rounded-xl bg-rose-600 hover:bg-rose-500 disabled:opacity-50 text-white font-bold shadow-sm transition-colors"
              >
                Branch C: 220-Seat Closed → Cancel
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
            {/* VEN-08 Original */}
            <div
              className={`p-4 rounded-2xl border-2 ${
                spotlight.original_room_closed
                  ? "bg-amber-50/70 border-amber-300"
                  : "bg-indigo-50/70 border-indigo-300"
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="font-mono font-extrabold text-slate-800">VEN-08 · Original Room</span>
                <span
                  className={`px-2 py-0.5 rounded-md text-[10px] font-mono font-bold uppercase border ${
                    spotlight.original_room_closed
                      ? "bg-rose-100 text-rose-800 border-rose-300"
                      : "bg-indigo-100 text-indigo-800 border-indigo-300"
                  }`}
                >
                  {spotlight.original_room_closed ? "ROOM LOST (CLOSED)" : "ACTIVE BASELINE"}
                </span>
              </div>
              <div className="text-sm font-extrabold text-slate-900 mt-1.5">Heritage Workshop Hall</div>
              <div className="mt-3 space-y-1">
                <div className="flex justify-between text-[11px] font-semibold text-slate-700 tabular-nums">
                  <span>Demand: 200 attendees</span><span>Capacity: 250 seats</span>
                </div>
                <div className="h-2.5 rounded-full bg-white border border-slate-200 overflow-hidden">
                  <div className={`h-full rounded-full ${spotlight.original_room_closed ? "bg-amber-500" : "bg-indigo-600"}`} style={{ width: "80%" }} />
                </div>
              </div>
              <div className="text-[11px] text-slate-600 mt-2.5">
                {spotlight.original_room_closed
                  ? "Unavailable — closed during update; 200-seat workshop must relocate."
                  : "Baseline room in Starting Plan v1 (₹2,000 room operating cost)."}
              </div>
            </div>

            {/* VEN-10 120-Seat Rejected */}
            <div className="p-4 rounded-2xl bg-rose-50/85 border-2 border-rose-300">
              <div className="flex items-center justify-between">
                <span className="font-mono font-extrabold text-rose-900">VEN-10 · 120-Seat Option</span>
                <span className="px-2 py-0.5 rounded-md text-[10px] font-mono font-bold bg-rose-600 text-white flex items-center gap-1">
                  <XCircle className="w-3 h-3" /> REJECTED (120 &lt; 200)
                </span>
              </div>
              <div className="text-sm font-extrabold text-slate-900 mt-1.5">Founders Compact Seminar Room</div>
              <div className="mt-3 space-y-1">
                <div className="flex justify-between text-[11px] font-semibold text-rose-800 tabular-nums">
                  <span>Demand: 200 attendees</span><span>Capacity: 120 seats (-80 deficit)</span>
                </div>
                <div className="h-2.5 rounded-full bg-white border border-rose-200 overflow-hidden">
                  <div className="h-full bg-rose-500 rounded-full" style={{ width: "100%" }} />
                </div>
              </div>
              <div className="text-[11px] text-rose-900/80 mt-2.5">
                Smaller 120-seat room alone cannot serve 200 people (0 completion credit if used).
              </div>
            </div>

            {/* VEN-09 220-Seat Selected */}
            <div
              className={`p-4 rounded-2xl border-2 ${
                wsRowInActive?.room_id === "VEN-09"
                  ? "bg-emerald-50 border-emerald-500 shadow-lg shadow-emerald-500/15"
                  : "bg-emerald-50/75 border-emerald-300"
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="font-mono font-extrabold text-emerald-950">VEN-09 · 220-Seat Option</span>
                <span className="px-2 py-0.5 rounded-md text-[10px] font-mono font-bold bg-emerald-600 text-white flex items-center gap-1">
                  <CheckCircle2 className="w-3 h-3" />
                  {spotlight.replacement_220_room?.status === "closed"
                    ? "CLOSED (BRANCH C)"
                    : wsRowInActive?.room_id === "VEN-09"
                    ? wsRowInActive?.moved_slot
                      ? "SELECTED · SHIFTED SLOT"
                      : "SELECTED BY CP-SAT"
                    : "FEASIBLE STANDBY (220 ≥ 200)"}
                </span>
              </div>
              <div className="text-sm font-extrabold text-slate-900 mt-1.5">Nexus Innovation Studio</div>
              <div className="mt-3 space-y-1">
                <div className="flex justify-between text-[11px] font-semibold text-emerald-900 tabular-nums">
                  <span>Demand: 200 attendees</span><span>Capacity: 220 seats (90.9% fit)</span>
                </div>
                <div className="h-2.5 rounded-full bg-white border border-emerald-200 overflow-hidden">
                  <div className="h-full bg-emerald-500 rounded-full" style={{ width: "90.9%" }} />
                </div>
              </div>
              <div className="text-[11px] text-emerald-950/80 mt-2.5">
                Affordable within revised ₹3.5L budget, open at slot, and staffed with 2 skilled volunteers.
              </div>
            </div>
          </div>
        </section>
      )}

      {/* 3. Five Distinct Color-Striped KPI Cards */}
      <section className="grid grid-cols-2 lg:grid-cols-5 gap-4 tabular-nums">
        <div className="surface-card rounded-2xl p-4 border-t-4 border-t-emerald-500">
          <div className="text-[11px] font-bold uppercase tracking-wider text-slate-500">Credited Feasible Events</div>
          <div className="text-2xl font-extrabold text-slate-900 mt-1.5">
            {counts.credited} <span className="text-sm font-semibold text-slate-400">/ {scheduleRows.length}</span>
          </div>
          <div className="text-[11px] font-semibold text-emerald-700 mt-1.5 flex items-center gap-1">
            <Lock className="w-3 h-3" /> {counts.completed} Fixed · {counts.moved} Moved · {counts.cancelled} Cancelled
          </div>
        </div>

        <div className="surface-card rounded-2xl p-4 border-t-4 border-t-indigo-600">
          <div className="text-[11px] font-bold uppercase tracking-wider text-slate-500">Revised Budget Ceiling</div>
          <div className="text-2xl font-extrabold text-indigo-700 mt-1.5">{formatINR(financials.available_budget_inr)}</div>
          <div className="text-[11px] font-medium text-slate-500 mt-1.5">
            {financials.budget_delta_inr ? `Delta: ${formatINR(financials.budget_delta_inr)}` : "Starting operational ceiling"}
          </div>
        </div>

        <div className="surface-card rounded-2xl p-4 border-t-4 border-t-sky-500">
          <div className="text-[11px] font-bold uppercase tracking-wider text-slate-500">Total Upcoming Spend</div>
          <div className="text-2xl font-extrabold text-slate-900 mt-1.5">{formatINR(financials.total_spend_inr)}</div>
          <div className="text-[11px] font-medium text-slate-500 mt-1.5">Exact sum of active Event + Room costs</div>
        </div>

        <div className="surface-card rounded-2xl p-4 border-t-4 border-t-teal-500">
          <div className="text-[11px] font-bold uppercase tracking-wider text-slate-500">Remaining Funds</div>
          <div className="text-2xl font-extrabold text-teal-700 mt-1.5">{formatINR(financials.remaining_funds_inr)}</div>
          <div className="text-[11px] font-semibold text-teal-700/90 mt-1.5 flex items-center gap-1">
            <Wallet className="w-3 h-3" /> Ceiling − Total Spend verified
          </div>
        </div>

        <button
          type="button"
          onClick={() => setShowUnassigned(!showUnassigned)}
          className="surface-card rounded-2xl p-4 border-t-4 border-t-amber-500 text-left hover:shadow-lg transition-all"
        >
          <div className="flex items-center justify-between text-[11px] font-bold uppercase tracking-wider text-slate-500">
            <span>Unassigned Volunteers</span><span className="text-indigo-600 underline">Inspect</span>
          </div>
          <div className="text-2xl font-extrabold text-amber-600 mt-1.5">
            {unassignedCount} <span className="text-sm font-semibold text-slate-400">of 50</span>
          </div>
          <div className="text-[11px] font-medium text-slate-600 mt-1.5 flex items-center gap-1">
            <UserCheck className="w-3 h-3 text-indigo-600" /> {assignedCount} assigned to upcoming shifts
          </div>
        </button>
      </section>

      {showUnassigned && (
        <section className="surface-panel rounded-2xl p-4 space-y-3 text-xs">
          <div className="flex items-center justify-between">
            <h3 className="font-extrabold text-slate-900 flex items-center gap-2">
              <UserMinus className="w-4 h-4 text-amber-600" />
              Unassigned Available Volunteers in v{activeVer} ({unassignedVols.length} Standby)
            </h3>
            <button onClick={() => setShowUnassigned(false)} className="text-slate-400 hover:text-slate-900"><X className="w-4 h-4" /></button>
          </div>
          {unassignedVols.length === 0 ? (
            <p className="text-slate-600">All 50 available volunteers are assigned to upcoming shifts.</p>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-2.5">
              {unassignedVols.map((v: any) => (
                <div key={v.code} className="p-3 rounded-xl bg-amber-50/70 border border-amber-200">
                  <div className="flex items-center justify-between">
                    <span className="font-mono font-bold text-amber-800">{v.code}</span>
                    <span className="text-[10px] font-medium text-slate-500">{v.department}</span>
                  </div>
                  <div className="font-bold text-slate-900 mt-0.5">{v.name}</div>
                  <div className="flex flex-wrap gap-1 mt-1.5">
                    {(v.skills || []).map((sk: string) => (
                      <span key={sk} className="px-2 py-0.5 rounded bg-white border border-amber-200 text-indigo-700 font-medium text-[10px]">{sk}</span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      )}

      {/* 4. Revised Schedule Table + Change Log */}
      <section className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        <div className="xl:col-span-8 surface-panel rounded-3xl p-5 sm:p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-base sm:text-lg font-extrabold text-slate-900">
                Revised Schedule — Step v{activeVer} ({filteredSchedule.length} Events)
              </h2>
              <p className="text-xs text-slate-500">Event IDs, slots, rooms, minimum staffing, operational status, and verified costs.</p>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={() => setShowAddEventModal(true)}
                className="flex items-center gap-1 px-3 py-1.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-bold shadow-sm transition-colors"
              >
                <Plus className="w-3.5 h-3.5" /> Add Event
              </button>
              <div className="relative">
                <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Search ID, event, room..."
                  className="bg-slate-50 border border-slate-300 rounded-xl pl-8 pr-3 py-1.5 text-xs text-slate-900 placeholder:text-slate-400 focus:outline-none focus:border-indigo-500 w-48"
                />
              </div>
              <div className="flex items-center gap-1 p-1 rounded-xl bg-slate-100 border border-slate-200 text-[11px]">
                {["ALL", "CHANGED", "Completed", "Scheduled", "Moved", "Cancelled"].map((st) => (
                  <button
                    key={st}
                    type="button"
                    onClick={() => setStatusFilter(st)}
                    className={`px-2.5 py-1 rounded-lg font-bold transition-colors ${
                      statusFilter === st
                        ? st === "CHANGED"
                          ? "bg-amber-500 text-white shadow-sm"
                          : "bg-indigo-600 text-white shadow-sm"
                        : "text-slate-600 hover:text-slate-900"
                    }`}
                  >
                    {st === "CHANGED" ? `Changed (${changeLog.length})` : st}
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="overflow-x-auto max-h-[600px] overflow-y-auto rounded-2xl border border-slate-200">
            <table className="w-full text-left border-collapse text-xs tabular-nums">
              <thead className="sticky top-0 z-10 bg-slate-100 text-[11px] font-bold uppercase tracking-wider text-slate-600 border-b border-slate-200">
                <tr>
                  <th className="py-3 px-3.5">Event ID</th>
                  <th className="py-3 px-3">Slot</th>
                  <th className="py-3 px-3">Room (Cap)</th>
                  <th className="py-3 px-3">Staffing</th>
                  <th className="py-3 px-3">Status</th>
                  <th className="py-3 px-3.5 text-right">Cost</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200/80 bg-white">
                {filteredSchedule.map((r, idx) => {
                  const diffEntry = changedMap.get(r.event_id);
                  const rowAccent = diffEntry
                    ? diffEntry.action === "CANCELLED"
                      ? "bg-rose-50/55 border-l-4 border-l-rose-500"
                      : "bg-amber-50/55 border-l-4 border-l-amber-500"
                    : idx % 2 === 1
                    ? "bg-slate-50/55"
                    : "bg-white";
                  return (
                  <tr key={r.event_id} className={`${rowAccent} hover:bg-indigo-50/50 transition-colors`}>
                    <td className="py-3 px-3.5 align-top">
                      <div className="flex items-center gap-1.5">
                        <span className="font-mono font-extrabold text-indigo-700">{r.event_id}</span>
                        <span className="px-1.5 py-0.5 rounded bg-slate-200/80 text-[10px] font-mono font-bold text-slate-700">P{r.priority}</span>
                      </div>
                      <div className="font-bold text-slate-900 mt-0.5">{r.name}</div>
                      <div className="text-[11px] text-slate-500">{r.attendees} attendees</div>
                    </td>
                    <td className="py-3 px-3 align-top font-mono text-[11px]">
                      <div className="font-semibold text-slate-800">{r.slot}</div>
                      {r.moved_slot && r.baseline_slot && <div className="text-[10px] text-amber-700 font-semibold mt-0.5">was {r.baseline_slot}</div>}
                    </td>
                    <td className="py-3 px-3 align-top">
                      {r.room_id ? (
                        <>
                          <div className="font-bold text-slate-900"><span className="font-mono text-indigo-700">{r.room_id}</span> · {r.room_capacity} seats</div>
                          <div className="text-[11px] text-slate-500 truncate max-w-[170px]">{r.room_name}</div>
                          {r.moved_room && r.baseline_room_id && <div className="text-[10px] text-amber-700 font-mono font-semibold mt-0.5">from {r.baseline_room_id}</div>}
                        </>
                      ) : <span className="text-rose-600 font-mono font-bold">—</span>}
                    </td>
                    <td className="py-3 px-3 align-top">
                      {r.status === "Cancelled" ? <span className="text-slate-400">Released</span> : (
                        <>
                          <div className="font-mono font-bold text-slate-800">{r.staffing?.assigned_count}/{r.staffing?.required_count} vols</div>
                          <div className="text-[10px] font-mono text-slate-500 truncate max-w-[130px]" title={(r.staffing?.volunteers || []).join(", ")}>{(r.staffing?.volunteers || []).join(", ")}</div>
                        </>
                      )}
                    </td>
                    <td className="py-3 px-3 align-top">
                      <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-extrabold uppercase border ${
                        r.status === "Completed" ? "bg-emerald-100 text-emerald-800 border-emerald-300"
                        : r.status === "Moved" ? "bg-amber-100 text-amber-800 border-amber-300"
                        : r.status === "Cancelled" ? "bg-rose-100 text-rose-800 border-rose-300"
                        : "bg-indigo-50 text-indigo-800 border-indigo-200"
                      }`}>
                        {r.status === "Completed" && <Lock className="w-2.5 h-2.5" />}{r.status}
                      </span>
                      {r.requirements_met && <div className="text-[10px] font-semibold text-emerald-700 mt-1 flex items-center gap-1"><CheckCircle2 className="w-3 h-3" /> Credited</div>}
                    </td>
                    <td className="py-3 px-3.5 align-top text-right font-mono">
                      {r.status === "Completed" ? (
                        <div><div className="text-emerald-700 font-bold">Fixed (₹0)</div><div className="text-[10px] text-slate-400">Paid pre-clock</div></div>
                      ) : r.status === "Cancelled" ? <span className="text-slate-400">₹0</span> : (
                        <div><div className="font-extrabold text-slate-900">{formatINR(r.total_cost_inr)}</div><div className="text-[10px] text-slate-500">{formatINR(r.event_cost_inr)} + {formatINR(r.room_cost_inr)}</div></div>
                      )}
                    </td>
                  </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>

        <div className="xl:col-span-4 surface-panel rounded-3xl p-5 sm:p-6 space-y-4 flex flex-col">
          <div>
            <div className="flex items-center justify-between">
              <h2 className="text-base sm:text-lg font-extrabold text-slate-900">Change Log &amp; Reasons</h2>
              <span className="px-2.5 py-0.5 rounded-md bg-violet-100 border border-violet-300 font-mono font-bold text-[11px] text-violet-800">{changeLog.length} Diff(s) in v{activeVer}</span>
            </div>
            <p className="text-xs text-slate-600 mt-1">
              {activeStep?.update_applied?.summary || "Starting plan baseline — trigger an update above to inspect exact diffs and reasons."}
            </p>
          </div>

          {activeStep?.update_applied?.impact && (
            <div className="p-3.5 rounded-2xl grid grid-cols-3 gap-2 text-center text-xs tabular-nums surface-well">
              <div className="p-2 rounded-xl bg-amber-50 border border-amber-200"><div className="text-[10px] font-bold text-amber-800 uppercase">Moved Room</div><div className="text-lg font-extrabold text-amber-700 mt-0.5">{activeStep.update_applied.impact.events_moved_room}</div></div>
              <div className="p-2 rounded-xl bg-indigo-50 border border-indigo-200"><div className="text-[10px] font-bold text-indigo-800 uppercase">Shifted Slot</div><div className="text-lg font-extrabold text-indigo-700 mt-0.5">{activeStep.update_applied.impact.events_rescheduled_slot}</div></div>
              <div className="p-2 rounded-xl bg-rose-50 border border-rose-200"><div className="text-[10px] font-bold text-rose-800 uppercase">Cancelled</div><div className="text-lg font-extrabold text-rose-700 mt-0.5">{activeStep.update_applied.impact.events_cancelled_this_step}</div></div>
            </div>
          )}

          <div className="flex-1 space-y-2.5 max-h-[510px] overflow-y-auto pr-1">
            {changeLog.length === 0 ? (
              <div className="p-6 rounded-2xl bg-emerald-50/60 border border-dashed border-emerald-300 text-center text-xs text-slate-600 space-y-2">
                <CheckCircle2 className="w-8 h-8 text-emerald-600 mx-auto" />
                <div className="font-extrabold text-slate-900">Zero Disrupted Events in This Step</div>
                <p>All 30/30 events are feasibly placed in Starting Plan v1. Run the 3 Ordered Updates or Demo Case above to see live rescheduling.</p>
              </div>
            ) : (
              changeLog.map((c: any) => (
                <div
                  key={`${c.event_id}-${c.action}`}
                  className={`p-3.5 rounded-2xl border-l-4 space-y-2 text-xs ${
                    c.action === "CANCELLED"
                      ? "bg-rose-50/75 border border-rose-200 border-l-rose-500"
                      : "bg-amber-50/65 border border-amber-200 border-l-amber-500"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono font-extrabold text-indigo-800">{c.event_id} <span className="text-slate-500 font-normal">· {c.attendees}p · P{c.priority}</span></span>
                    <span className={`px-2 py-0.5 rounded text-[10px] font-mono font-bold uppercase ${c.action === "CANCELLED" ? "bg-rose-600 text-white" : "bg-amber-500 text-white"}`}>{c.action.replace(/_/g, " ")}</span>
                  </div>
                  <div className="font-extrabold text-slate-900">{c.event_name}</div>
                  <div className="p-2.5 rounded-xl bg-white border border-slate-200 font-mono text-[11px] space-y-1">
                    <div className="flex items-center gap-1.5 text-slate-700">
                      <span className="text-slate-400">Room:</span>
                      <span className="line-through text-slate-400">{c.from_room}</span>
                      <ArrowRight className="w-3 h-3 text-indigo-600 shrink-0" />
                      <span className={c.action === "CANCELLED" ? "text-rose-700 font-bold" : "text-emerald-700 font-bold"}>{c.to_room}</span>
                    </div>
                    <div className="flex items-center justify-between text-[10px] text-slate-500">
                      <span>Slot: {c.from_slot} → {c.to_slot}</span>
                      <span className={`font-bold ${c.cost_delta_inr <= 0 ? "text-emerald-700" : "text-amber-700"}`}>{c.cost_delta_inr > 0 ? "+" : ""}{formatINR(c.cost_delta_inr)}</span>
                    </div>
                    {Array.isArray(c.from_staffing) &&
                      Array.isArray(c.to_staffing) &&
                      c.from_staffing.join(",") !== c.to_staffing.join(",") && (
                        <div className="text-[10px] text-indigo-700 pt-0.5 border-t border-slate-100">
                          Staffing: {(c.from_staffing || []).join(", ") || "none"} → {(c.to_staffing || []).join(", ") || "released"}
                        </div>
                      )}
                  </div>
                  <p className="text-[11px] text-slate-700 leading-relaxed">{c.reason}</p>
                </div>
              ))
            )}
          </div>
        </div>
      </section>

      <DatasetImportModal
        open={showImportModal}
        busy={busy}
        onClose={() => setShowImportModal(false)}
        onImport={importDataset}
      />

      <AddEventModal
        open={showAddEventModal}
        busy={busy}
        venues={state?.venues || []}
        existingCodes={(state?.schedule || []).map((r: any) => r.event_id)}
        remainingFunds={Number(financials.remaining_funds_inr ?? 0)}
        onClose={() => setShowAddEventModal(false)}
        onAddEvent={addEvent}
      />
    </div>
  );
}
