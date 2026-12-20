"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { AlertTriangle, Brain, Cpu, DollarSign, RefreshCw, ShieldCheck } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function ExplainableAICenterPage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiFetch("/api/intelligence/explainable-ai");
      setData(res);
    } catch (e: any) {
      setError(e.message || "Failed to load Explainable AI briefing.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData();
  }, [loadData]);

  if (loading && !data) {
    return (
      <div className="space-y-4 animate-pulse">
        <div className="h-24 rounded-2xl bg-slate-900/70 border border-slate-800" />
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="h-44 rounded-2xl bg-slate-900/70 border border-slate-800" />
          ))}
        </div>
      </div>
    );
  }

  if (error && !data) {
    return (
      <div className="p-6 rounded-2xl bg-red-950/40 border border-red-500/40 text-xs text-red-200 space-y-3">
        <div className="font-bold text-sm">Unable to load Explainable AI Center</div>
        <p>{error}</p>
        <button onClick={loadData} className="px-3 py-1.5 rounded-lg bg-red-600 text-white font-semibold">Retry</button>
      </div>
    );
  }

  const q = data?.seven_questions || {};
  const agents = data?.agent_recommendations || [];

  return (
    <div className="space-y-6">
      <div className="p-5 rounded-2xl bg-gradient-to-r from-indigo-950/70 via-slate-900 to-violet-950/60 border border-indigo-500/35 flex flex-wrap items-center justify-between gap-4">
        <div className="max-w-3xl">
          <div className="text-[11px] font-mono text-cyan-400 uppercase tracking-wider">Decision Transparency &amp; Governance</div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2 mt-0.5">
            <Brain className="w-5 h-5 text-violet-400" /> Explainable AI Center
          </h1>
          <p className="text-xs text-slate-300 mt-1.5 leading-relaxed">{data?.authority_statement}</p>
        </div>
        <div className="flex items-center gap-2">
          <Link href="/impact-graph" className="px-3 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 border border-slate-700 text-xs font-semibold text-cyan-300">
            View Crisis Impact Graph
          </Link>
          <button onClick={loadData} className="px-3.5 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-xs font-bold text-white flex items-center gap-1.5">
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} /> Refresh
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 text-xs">
        <section className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2.5">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-bold text-white">1. {q.what_happened?.question || "What happened?"}</h2>
            <span className="px-2 py-0.5 rounded-full text-[10px] font-mono bg-slate-800 text-cyan-300">
              {q.what_happened?.incidents?.length || 0} incident(s)
            </span>
          </div>
          <p className="text-slate-300">{q.what_happened?.summary}</p>
          <div className="space-y-1.5 max-h-48 overflow-y-auto">
            {(q.what_happened?.incidents || []).length === 0 ? (
              <div className="p-2.5 rounded-lg bg-emerald-950/30 border border-emerald-500/30 text-emerald-200">No active or recent disruptions recorded.</div>
            ) : (
              q.what_happened.incidents.map((inc: any) => (
                <div key={inc.code} className="p-2.5 rounded-lg bg-slate-950/80 border border-slate-800 flex items-center justify-between gap-2">
                  <div>
                    <span className="font-mono text-cyan-400 mr-1.5">{inc.code}</span>
                    <span className="text-slate-200 font-medium">{inc.title}</span>
                  </div>
                  <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${inc.severity === "critical" ? "bg-red-500/20 text-red-300" : "bg-amber-500/20 text-amber-300"}`}>
                    {inc.status}
                  </span>
                </div>
              ))
            )}
          </div>
        </section>

        <section className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2.5">
          <h2 className="text-sm font-bold text-white">2. {q.affected_events_and_resources?.question || "Which events and resources are affected?"}</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <div className="p-2.5 rounded-xl bg-red-950/25 border border-red-500/30 space-y-1">
              <div className="font-bold text-red-300 uppercase text-[10px]">Direct Impacts ({q.affected_events_and_resources?.direct_impacts?.length || 0})</div>
              {(q.affected_events_and_resources?.direct_impacts || []).slice(0, 6).map((im: any, idx: number) => (
                <div key={idx} className="text-[11px] text-slate-200">• <strong>{im.entity}</strong>: {im.detail}</div>
              ))}
              {!(q.affected_events_and_resources?.direct_impacts?.length) && <div className="text-[11px] text-slate-400">None detected.</div>}
            </div>
            <div className="p-2.5 rounded-xl bg-amber-950/25 border border-amber-500/30 space-y-1">
              <div className="font-bold text-amber-300 uppercase text-[10px]">Cascading Downstream ({q.affected_events_and_resources?.cascading_impacts?.length || 0})</div>
              {(q.affected_events_and_resources?.cascading_impacts || []).slice(0, 6).map((im: any, idx: number) => (
                <div key={idx} className="text-[11px] text-slate-200">• <strong>{im.entity}</strong>: {im.detail}</div>
              ))}
              {!(q.affected_events_and_resources?.cascading_impacts?.length) && <div className="text-[11px] text-slate-400">No cascading impacts active.</div>}
            </div>
          </div>
        </section>

        <section className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2.5">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-bold text-white">3. {q.why_current_plan_infeasible?.question || "Why is the current plan no longer feasible?"}</h2>
            <span className={`px-2 py-0.5 rounded-full text-[10px] font-bold ${q.why_current_plan_infeasible?.is_live_schedule_feasible ? "bg-emerald-500/20 text-emerald-300" : "bg-red-500/20 text-red-300"}`}>
              {q.why_current_plan_infeasible?.is_live_schedule_feasible ? "FEASIBLE (12/12 HC)" : `${q.why_current_plan_infeasible?.violation_count} VIOLATION(S)`}
            </span>
          </div>
          <p className="text-slate-300">{q.why_current_plan_infeasible?.summary}</p>
          {(q.why_current_plan_infeasible?.violations || []).length > 0 && (
            <ul className="space-y-1 max-h-40 overflow-y-auto">
              {q.why_current_plan_infeasible.violations.map((v: string, idx: number) => (
                <li key={idx} className="p-2 rounded-lg bg-red-950/35 border border-red-500/30 text-red-200 text-[11px]">{v}</li>
              ))}
            </ul>
          )}
        </section>

        <section className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2.5">
          <h2 className="text-sm font-bold text-white flex items-center gap-1.5">
            <DollarSign className="w-4 h-4 text-emerald-400" />
            6. {q.financial_and_operational_consequences?.question || "What are the financial and operational consequences?"}
          </h2>
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
            <div className="p-2.5 rounded-xl bg-slate-950 border border-slate-800">
              <div className="text-[10px] text-slate-400">Remaining Ceiling</div>
              <div className="text-sm font-bold text-emerald-300">₹{(q.financial_and_operational_consequences?.current_remaining_budget_inr ?? 0).toLocaleString("en-IN")}</div>
            </div>
            <div className="p-2.5 rounded-xl bg-slate-950 border border-slate-800">
              <div className="text-[10px] text-slate-400">Recommended Spend</div>
              <div className="text-sm font-bold text-cyan-300">₹{(q.financial_and_operational_consequences?.recommended_total_spend_inr ?? 0).toLocaleString("en-IN")}</div>
            </div>
            <div className="p-2.5 rounded-xl bg-slate-950 border border-slate-800">
              <div className="text-[10px] text-slate-400">Remaining After Plan</div>
              <div className="text-sm font-bold text-white">₹{(q.financial_and_operational_consequences?.recommended_remaining_after_inr ?? 0).toLocaleString("en-IN")}</div>
            </div>
          </div>
          <div className="flex flex-wrap gap-2 text-[11px] text-slate-300">
            <span className="px-2 py-1 rounded bg-slate-950 border border-slate-800">Venue Relocations: <strong>{q.financial_and_operational_consequences?.operational_changes?.venue_relocations ?? 0}</strong></span>
            <span className="px-2 py-1 rounded bg-slate-950 border border-slate-800">Time Shifts: <strong>{q.financial_and_operational_consequences?.operational_changes?.time_shifts ?? 0}</strong></span>
            <span className="px-2 py-1 rounded bg-slate-950 border border-slate-800">Volunteer Reassignments: <strong>{q.financial_and_operational_consequences?.operational_changes?.volunteer_reassignments ?? 0}</strong></span>
            <span className="px-2 py-1 rounded bg-slate-950 border border-slate-800">Cancellations: <strong>{q.financial_and_operational_consequences?.operational_changes?.cancellations ?? 0}</strong></span>
          </div>
        </section>
      </div>

      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-4 text-xs">
        <div>
          <h2 className="text-sm font-bold text-white">4. {q.alternatives_evaluated?.question || "What alternatives were evaluated?"}</h2>
          {(q.alternatives_evaluated?.strategies || []).length === 0 ? (
            <p className="text-slate-400 mt-1">
              No recovery batch evaluated yet. Trigger a disruption in <Link href="/judge-mode" className="text-cyan-400 underline">Judge Mode</Link> or <Link href="/crisis" className="text-cyan-400 underline">Crisis Control Room</Link>.
            </p>
          ) : (
            <div className="overflow-x-auto mt-2">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="border-b border-slate-800 text-[11px] text-slate-400">
                    <th className="py-2 pr-3">Strategy</th>
                    <th className="py-2 pr-3">Solver</th>
                    <th className="py-2 pr-3">12 HC</th>
                    <th className="py-2 pr-3">Preserved</th>
                    <th className="py-2 pr-3">Moved/Delayed/Cancelled</th>
                    <th className="py-2 pr-3">Total Spend</th>
                    <th className="py-2 pr-3">Remaining</th>
                    <th className="py-2">Disruption</th>
                  </tr>
                </thead>
                <tbody>
                  {q.alternatives_evaluated.strategies.map((st: any) => (
                    <tr key={st.plan_code} className="border-b border-slate-800/60">
                      <td className="py-2 pr-3 font-semibold text-white">{st.strategy_name} <span className="text-[10px] font-mono text-cyan-400">({st.plan_code})</span></td>
                      <td className="py-2 pr-3 font-mono text-emerald-300">{st.solver_status}</td>
                      <td className="py-2 pr-3">{st.all_constraints_valid ? "YES" : "NO"}</td>
                      <td className="py-2 pr-3 font-bold text-white">{st.events_preserved}/30</td>
                      <td className="py-2 pr-3 text-slate-300">{st.events_moved_venue} / {st.events_delayed} / {st.events_cancelled}</td>
                      <td className="py-2 pr-3 font-mono">₹{st.total_spend?.toLocaleString("en-IN")}</td>
                      <td className="py-2 pr-3 font-mono text-emerald-300">₹{st.remaining_budget?.toLocaleString("en-IN")}</td>
                      <td className="py-2 font-mono">{st.disruption_score}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        <div className="pt-3 border-t border-slate-800 space-y-2">
          <h2 className="text-sm font-bold text-white">5. {q.why_recommended?.question || "Why was a particular alternative recommended?"}</h2>
          <p className="p-3 rounded-xl bg-blue-950/40 border border-blue-500/35 text-slate-100">{q.why_recommended?.rationale}</p>
          {(q.why_recommended?.event_change_explanations || []).length > 0 && (
            <div className="space-y-1.5">
              <div className="text-[11px] font-semibold text-slate-400 uppercase">Per-Event Solver Explanations (Moved / Delayed / Cancelled)</div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2 max-h-60 overflow-y-auto">
                {q.why_recommended.event_change_explanations.map((ev: any) => (
                  <div key={ev.event_code} className="p-2.5 rounded-xl bg-slate-950 border border-slate-800">
                    <div className="flex items-center justify-between">
                      <span className="font-mono text-cyan-400 font-bold">{ev.event_code} — {ev.event_name}</span>
                      <span className="px-1.5 py-0.5 rounded bg-violet-500/20 text-violet-300 text-[10px] uppercase">{ev.change_type}</span>
                    </div>
                    <div className="text-[11px] text-slate-400 mt-0.5">
                      {ev.original_venue || "—"} ({ev.original_time || "—"}) -&gt; {ev.new_venue || "Cancelled"} ({ev.new_time || "—"})
                    </div>
                    <div className="text-[11px] text-slate-200 mt-1">{ev.explanation}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="pt-3 border-t border-slate-800 space-y-2">
          <h2 className="text-sm font-bold text-white flex items-center gap-1.5">
            <AlertTriangle className="w-4 h-4 text-amber-400" />
            7. {q.remaining_risks?.question || "What risks remain after applying the recommendation?"}
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
            {(q.remaining_risks?.open_risks || []).slice(0, 6).map((rk: any) => (
              <div key={rk.code} className="p-2.5 rounded-xl bg-slate-950 border border-slate-800">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-amber-300 font-bold">{rk.code}</span>
                  <span className="text-[10px] uppercase px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-200">{rk.severity}</span>
                </div>
                <div className="font-semibold text-white mt-0.5">{rk.title}</div>
                <div className="text-[11px] text-slate-400 mt-0.5">Mitigation: {rk.mitigation}</div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            <Cpu className="w-4 h-4 text-cyan-400" /> Specialist AI Recommendations (All 8 Required Explainability Fields)
          </h2>
          <Link href="/ai-center" className="text-xs text-cyan-400 hover:underline">Run New 13-Agent Analysis -&gt;</Link>
        </div>

        {agents.length === 0 ? (
          <div className="p-6 rounded-2xl bg-slate-900/70 border border-slate-800 text-xs text-slate-400">
            No agent runs recorded yet. Visit <Link href="/ai-center" className="text-cyan-400 underline">AI Intelligence Center</Link> or run recovery in Judge Mode.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4 text-xs">
            {agents.map((ag: any) => (
              <div key={ag.agent_id} className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="font-bold text-white text-sm">{ag.agent_name}</div>
                    <div className="text-[10px] font-mono text-slate-400">Source: {ag.inference_source}</div>
                  </div>
                  <span className="px-2 py-0.5 rounded-full text-[10px] font-mono bg-blue-500/15 text-cyan-300 border border-blue-500/30">
                    Conf {Math.round((ag.confidence_score ?? 0.85) * 100)}% • Unc {Math.round((ag.uncertainty_score ?? 0.15) * 100)}%
                  </span>
                </div>
                <div>
                  <span className="text-[10px] uppercase text-slate-500 font-bold">Recommendation:</span>
                  <p className="text-slate-100 mt-0.5">{ag.recommendation}</p>
                </div>
                <div>
                  <span className="text-[10px] uppercase text-slate-500 font-bold">Supporting Evidence:</span>
                  <ul className="list-disc pl-4 text-slate-300 space-y-0.5 mt-0.5">
                    {(ag.supporting_evidence || []).slice(0, 3).map((ev: string, i: number) => <li key={i}>{ev}</li>)}
                  </ul>
                </div>
                <div className="flex flex-wrap gap-1">
                  <span className="text-[10px] uppercase text-slate-500 font-bold mr-1">Affected:</span>
                  {(ag.affected_entities || []).slice(0, 5).map((ent: string, i: number) => (
                    <span key={i} className="px-1.5 py-0.5 rounded bg-slate-950 border border-slate-700 font-mono text-[10px] text-cyan-300">{ent}</span>
                  ))}
                  {!(ag.affected_entities || []).length && <span className="text-slate-400">Festival-wide</span>}
                </div>
                <div className="grid grid-cols-2 gap-2 pt-1 border-t border-slate-800/80">
                  <div>
                    <span className="text-[10px] text-slate-500">Estimated Cost</span>
                    <div className="font-mono font-bold text-amber-300">₹{(ag.estimated_cost_inr ?? 0).toLocaleString("en-IN")}</div>
                  </div>
                  <div>
                    <span className="text-[10px] text-slate-500">Required Approval</span>
                    <div className="font-mono font-bold text-emerald-300 flex items-center gap-1 uppercase">
                      <ShieldCheck className="w-3 h-3" /> {ag.required_approval}
                    </div>
                  </div>
                </div>
                <div>
                  <span className="text-[10px] uppercase text-slate-500 font-bold">Expected Benefit:</span>
                  <div className="text-emerald-200/90">{ag.expected_benefit}</div>
                </div>
                <div>
                  <span className="text-[10px] uppercase text-slate-500 font-bold">Potential Risks:</span>
                  <div className="text-amber-200/90">{(ag.potential_risks || []).join(" • ")}</div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
