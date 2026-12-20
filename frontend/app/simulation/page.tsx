"use client";

import React, { useCallback, useEffect, useState } from "react";
import { ArrowUpRight, Copy, FlaskConical, Play, RotateCcw, ShieldAlert } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function SimulationLabPage() {
  const [sims, setSims] = useState<any[]>([]);
  const [venues, setVenues] = useState<any[]>([]);
  const [activeRes, setActiveRes] = useState<any>(null);

  const [name, setName] = useState("Compound Monsoon + 25% Budget Cut Rehearsal");
  const [mode, setMode] = useState<"what_if" | "rehearsal">("what_if");
  const [budgetCutPct, setBudgetCutPct] = useState<number>(20);
  const [volAbsences, setVolAbsences] = useState<number>(8);
  const [attSurgePct, setAttSurgePct] = useState<number>(10);
  const [severeWeather, setSevereWeather] = useState<boolean>(true);
  const [closedVenues, setClosedVenues] = useState<number[]>([3]);
  const [busy, setBusy] = useState<boolean>(false);
  const [msg, setMsg] = useState<string | null>(null);

  const loadData = useCallback(async () => {
    const [sList, vList] = await Promise.all([apiFetch("/api/simulations"), apiFetch("/api/venues")]);
    setSims(sList);
    setVenues(vList);
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const toggleVenue = (vid: number) => {
    setClosedVenues((prev) => (prev.includes(vid) ? prev.filter((x) => x !== vid) : [...prev, vid]));
  };

  const runScenario = async () => {
    setBusy(true);
    setMsg(null);
    try {
      const res = await apiFetch("/api/simulations/run", {
        method: "POST",
        body: JSON.stringify({
          name,
          mode,
          parameters: {
            budget_reduction_pct: budgetCutPct,
            volunteer_absences: volAbsences,
            attendance_increase_pct: attSurgePct,
            severe_weather: severeWeather,
            closed_venue_ids: closedVenues,
          },
        }),
      });
      setActiveRes(res);
      await loadData();
      setMsg(`Isolated ${mode === "rehearsal" ? "Digital Rehearsal" : "What-If Simulation"} completed via OR-Tools CP-SAT. Live schedule untouched!`);
    } catch (e: any) {
      setMsg(e.message);
    } finally {
      setBusy(false);
    }
  };

  const resetInputs = () => {
    setBudgetCutPct(0);
    setVolAbsences(0);
    setAttSurgePct(0);
    setSevereWeather(false);
    setClosedVenues([]);
    setActiveRes(null);
  };

  const duplicateSim = async (id: number) => {
    await apiFetch(`/api/simulations/${id}/duplicate`, { method: "POST" });
    await loadData();
  };

  const promoteSim = async (id: number) => {
    const res = await apiFetch(`/api/simulations/${id}/promote`, { method: "POST" });
    setMsg(`Promoted simulation into Recovery Proposal ${res.plan_code} (Approval ${res.approval_code} pending human review in Crisis Control Room).`);
    await loadData();
  };

  return (
    <div className="space-y-6">
      {/* Mandatory Simulation Isolation Banner */}
      <div className="p-4 rounded-2xl bg-violet-950/50 border border-violet-500/40 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <FlaskConical className="w-6 h-6 text-violet-300 shrink-0" />
          <div>
            <div className="text-xs font-mono uppercase text-violet-300 font-bold">
              ISOLATED SANDBOX • SIMULATED RESULTS ONLY — LIVE SCHEDULE NEVER MODIFIED
            </div>
            <h1 className="text-lg font-bold text-white">
              What-If Simulation Laboratory &amp; Festival Digital Rehearsal
            </h1>
          </div>
        </div>
        <button
          onClick={resetInputs}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-700 text-xs text-slate-200 hover:bg-slate-800"
        >
          <RotateCcw className="w-3.5 h-3.5" /> Reset Lab Parameters
        </button>
      </div>

      {msg && (
        <div className="p-3 rounded-xl bg-blue-950/60 border border-blue-500/40 text-xs text-cyan-200">
          {msg}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Scenario Designer */}
        <div className="lg:col-span-5 p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4 text-xs">
          <h2 className="text-sm font-bold text-white">Configure Hypothetical Scenario / Rehearsal</h2>

          <div>
            <label className="text-slate-400 block mb-1">Scenario Title</label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-white"
            />
          </div>

          <div className="grid grid-cols-2 gap-2">
            <button
              type="button"
              onClick={() => setMode("what_if")}
              className={`py-2 rounded-lg font-semibold border ${
                mode === "what_if"
                  ? "bg-blue-600/25 border-blue-500 text-cyan-300"
                  : "bg-slate-950 border-slate-800 text-slate-400"
              }`}
            >
              What-If Simulation
            </button>
            <button
              type="button"
              onClick={() => setMode("rehearsal")}
              className={`py-2 rounded-lg font-semibold border ${
                mode === "rehearsal"
                  ? "bg-violet-600/25 border-violet-500 text-violet-300"
                  : "bg-slate-950 border-slate-800 text-slate-400"
              }`}
            >
              Digital Rehearsal Mode
            </button>
          </div>

          <div className="space-y-3 pt-1">
            <div>
              <div className="flex justify-between text-slate-300 mb-1">
                <span>Simulated Budget Reduction</span>
                <strong className="text-amber-300">{budgetCutPct}%</strong>
              </div>
              <input
                type="range"
                min={0}
                max={60}
                step={5}
                value={budgetCutPct}
                onChange={(e) => setBudgetCutPct(Number(e.target.value))}
                className="w-full"
              />
            </div>

            <div>
              <div className="flex justify-between text-slate-300 mb-1">
                <span>Simulated Volunteer Absences</span>
                <strong className="text-cyan-300">{volAbsences} / 50 Volunteers</strong>
              </div>
              <input
                type="range"
                min={0}
                max={25}
                step={1}
                value={volAbsences}
                onChange={(e) => setVolAbsences(Number(e.target.value))}
                className="w-full"
              />
            </div>

            <div>
              <div className="flex justify-between text-slate-300 mb-1">
                <span>Attendance Surge Stress Test</span>
                <strong className="text-violet-300">+{attSurgePct}%</strong>
              </div>
              <input
                type="range"
                min={0}
                max={40}
                step={5}
                value={attSurgePct}
                onChange={(e) => setAttSurgePct(Number(e.target.value))}
                className="w-full"
              />
            </div>

            <label className="flex items-center gap-2 cursor-pointer text-slate-200">
              <input
                type="checkbox"
                checked={severeWeather}
                onChange={(e) => setSevereWeather(e.target.checked)}
              />
              Simulate Severe Storm (Blocks Uncovered Outdoor Venues)
            </label>

            <div>
              <div className="text-slate-400 mb-1.5">Simulate Venue Closures:</div>
              <div className="flex flex-wrap gap-1.5">
                {venues.map((v) => {
                  const closed = closedVenues.includes(v.id);
                  return (
                    <button
                      type="button"
                      key={v.id}
                      onClick={() => toggleVenue(v.id)}
                      className={`px-2 py-1 rounded border text-[11px] ${
                        closed
                          ? "bg-red-500/20 border-red-500 text-red-300 font-semibold"
                          : "bg-slate-950 border-slate-800 text-slate-400"
                      }`}
                    >
                      {v.code}
                    </button>
                  );
                })}
              </div>
            </div>
          </div>

          <button
            disabled={busy}
            onClick={runScenario}
            className="w-full py-2.5 rounded-xl bg-gradient-to-r from-violet-600 to-blue-600 hover:from-violet-500 hover:to-blue-500 text-white font-bold flex items-center justify-center gap-2"
          >
            <Play className="w-4 h-4" />
            {busy ? "Solving Isolated CP-SAT Model..." : "Run Isolated OR-Tools Simulation"}
          </button>
        </div>

        {/* Simulation Outcome & Historical Scenarios Comparison */}
        <div className="lg:col-span-7 space-y-4">
          {activeRes && (
            <div className="p-4 rounded-2xl bg-slate-900/80 border border-violet-500/40 space-y-3 text-xs">
              <div className="flex items-center justify-between">
                <div>
                  <span className="px-2 py-0.5 rounded bg-violet-500/20 text-violet-300 font-mono text-[10px] mr-2">
                    [SIMULATED] {activeRes.sim_code}
                  </span>
                  <strong className="text-white text-sm">{activeRes.name}</strong>
                </div>
                <div className="px-3 py-1 rounded-lg bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 font-bold">
                  Contingency Readiness: {activeRes.contingency_readiness_score}/100
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                {(activeRes.strategies_comparison || []).map((st: any) => (
                  <div key={st.strategy_code} className="p-3 rounded-xl bg-slate-950 border border-slate-800 space-y-1">
                    <div className="font-bold text-cyan-300">{st.strategy_name}</div>
                    <div className="text-[10px] font-mono text-slate-400">{st.solver_status} • {st.runtime_ms}ms</div>
                    <div>Preserved: <strong>{st.events_completed_or_scheduled}/30</strong></div>
                    <div>Venue Moves: <strong>{st.events_moved_venue}</strong></div>
                    <div>Cancelled: <strong>{st.events_cancelled}</strong></div>
                    <div>Sim Spend: <strong>₹{st.total_expenditure_inr?.toLocaleString("en-IN")}</strong></div>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-3">
            <h2 className="text-sm font-bold text-white">Saved Scenarios &amp; Rehearsal Reports ({sims.length})</h2>
            <div className="space-y-2 max-h-80 overflow-y-auto text-xs">
              {sims.map((s) => (
                <div
                  key={s.id}
                  className="p-3 rounded-xl bg-slate-950/80 border border-slate-800 flex flex-wrap items-center justify-between gap-2"
                >
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-violet-300">{s.sim_code}</span>
                      <span className="px-1.5 py-0.5 rounded bg-slate-800 text-[10px] uppercase">{s.mode}</span>
                      <strong className="text-white">{s.name}</strong>
                    </div>
                    <div className="text-[11px] text-slate-400 mt-0.5">
                      Readiness Score: <strong className="text-emerald-400">{s.contingency_readiness_score}/100</strong> •{" "}
                      {s.strategies_comparison?.length || 0} Validated Strategies • [SIMULATED ONLY]
                    </div>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <button
                      onClick={() => duplicateSim(s.id)}
                      className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-slate-200 flex items-center gap-1"
                    >
                      <Copy className="w-3 h-3" /> Duplicate
                    </button>
                    <button
                      onClick={() => promoteSim(s.id)}
                      className="px-2.5 py-1 rounded bg-blue-600/25 hover:bg-blue-600/40 border border-blue-500/40 text-cyan-300 flex items-center gap-1"
                    >
                      <ArrowUpRight className="w-3 h-3" /> Promote to Proposal
                    </button>
                  </div>
                </div>
              ))}
              {sims.length === 0 && (
                <div className="text-slate-500 p-4 text-center">
                  No simulations saved yet. Configure parameters on the left and run an isolated CP-SAT test.
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}