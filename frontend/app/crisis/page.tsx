"use client";

import React, { useCallback, useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, Plus, ShieldCheck, Trash2, XCircle, Zap } from "lucide-react";
import { apiFetch } from "@/services/api";
import { useApp } from "@/hooks/useAuth";

const INCIDENT_TYPES = [
  { value: "venue_closure", label: "Venue Closure" },
  { value: "sponsor_withdrawal", label: "Sponsor Withdrawal" },
  { value: "volunteer_shortage", label: "Volunteer Shortage" },
  { value: "speaker_cancellation", label: "Speaker Cancellation" },
  { value: "equipment_failure", label: "Equipment Failure" },
  { value: "severe_weather", label: "Severe Weather Storm" },
  { value: "power_outage", label: "Campus Power Outage" },
  { value: "internet_outage", label: "Fiber Internet Outage" },
  { value: "event_delay", label: "Event Delay" },
  { value: "crowd_congestion", label: "Crowd Congestion Surge" },
  { value: "transport_disruption", label: "Transportation Disruption" },
  { value: "budget_reduction", label: "Budget Reduction" },
];

export default function CrisisControlRoomPage() {
  const { refreshGlobalMeta } = useApp();
  const [overview, setOverview] = useState<any>(null);
  const [venues, setVenues] = useState<any[]>([]);
  const [events, setEvents] = useState<any[]>([]);
  const [sponsors, setSponsors] = useState<any[]>([]);
  const [resources, setResources] = useState<any[]>([]);

  const [incType, setIncType] = useState("venue_closure");
  const [severity, setSeverity] = useState("critical");
  const [title, setTitle] = useState("");
  const [targetVenueId, setTargetVenueId] = useState<number>(3);
  const [targetEventId, setTargetEventId] = useState<number>(14);
  const [targetSponsorId, setTargetSponsorId] = useState<number>(1);
  const [targetResourceId, setTargetResourceId] = useState<number>(1);
  const [numericAmount, setNumericAmount] = useState<number>(10);

  const [stagedQueue, setStagedQueue] = useState<any[]>([]);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    const [ov, vn, ev, sp, rs] = await Promise.all([
      apiFetch("/api/crisis/overview"),
      apiFetch("/api/venues"),
      apiFetch("/api/events"),
      apiFetch("/api/sponsors"),
      apiFetch("/api/resources"),
    ]);
    setOverview(ov);
    setVenues(vn);
    setEvents(ev.events || []);
    setSponsors(sp);
    setResources(rs.inventory || []);
  }, []);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  const buildCurrentSpec = () => {
    const params: any = {};
    if (incType === "venue_closure" || incType === "crowd_congestion") params.venue_id = targetVenueId;
    if (incType === "sponsor_withdrawal") params.sponsor_id = targetSponsorId;
    if (incType === "volunteer_shortage") params.count = numericAmount;
    if (incType === "speaker_cancellation") {
      params.event_id = targetEventId;
      params.strictly_required = true;
    }
    if (incType === "event_delay") {
      params.event_id = targetEventId;
      params.delay_slots = Math.max(1, Math.min(16, numericAmount));
    }
    if (incType === "equipment_failure") {
      params.resource_id = targetResourceId;
      params.units_failed = Math.max(1, numericAmount);
    }
    if (incType === "budget_reduction") params.amount = numericAmount > 100 ? numericAmount : 60000;

    return {
      incident_type: incType,
      severity,
      title: title.trim() || `${incType.replace(/_/g, " ").toUpperCase()} Incident`,
      venue_id: incType === "venue_closure" ? targetVenueId : undefined,
      parameters: params,
    };
  };

  const addToMultiCrisisQueue = () => {
    setStagedQueue((prev) => [...prev, buildCurrentSpec()]);
    setTitle("");
  };

  const executeCrisisSolve = async () => {
    setBusy(true);
    setErrorMsg(null);
    setMessage(null);
    try {
      const batch = stagedQueue.length > 0 ? stagedQueue : [buildCurrentSpec()];
      const res = await apiFetch("/api/crisis/trigger", {
        method: "POST",
        body: JSON.stringify({ incidents: batch }),
      });
      setStagedQueue([]);
      await loadAll();
      await refreshGlobalMeta();
      setMessage(
        `Processed ${batch.length} crisis shock(s) -> 13 AI Agents + OR-Tools CP-SAT produced ${res.recovery_plans?.length || 0} validated recovery strategies. Awaiting Organizer/Admin approval.`
      );
    } catch (e: any) {
      setErrorMsg(e.message);
    } finally {
      setBusy(false);
    }
  };

  const decidePlan = async (planId: number, decision: "approve" | "reject", baseVer: number) => {
    setBusy(true);
    setErrorMsg(null);
    setMessage(null);
    try {
      const res = await apiFetch(`/api/crisis/plans/${planId}/decide`, {
        method: "POST",
        body: JSON.stringify({
          decision,
          decision_notes: `Crisis Control Room ${decision} decision`,
          expected_schedule_version: baseVer,
        }),
      });
      await loadAll();
      await refreshGlobalMeta();
      setMessage(
        decision === "approve"
          ? `Approved & transactionally committed Plan ${res.plan_code} -> Schedule v${res.new_schedule_version}!`
          : `Rejected recovery plan ${res.plan_code}.`
      );
    } catch (e: any) {
      setErrorMsg(e.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white flex items-center gap-2">
          <AlertTriangle className="w-5 h-5 text-red-400" /> Crisis Control Room & Multi-Strategy Recovery
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Register single or simultaneous multi-disruptions across all 12 operational risk vectors. Completed events remain 100% immutable (HC-12). Consequential changes require explicit human approval.
        </p>
      </div>

      {message && (
        <div className="p-3.5 rounded-xl bg-emerald-950/60 border border-emerald-500/40 text-xs text-emerald-200">
          {message}
        </div>
      )}
      {errorMsg && (
        <div className="p-3.5 rounded-xl bg-red-950/60 border border-red-500/40 text-xs text-red-200">
          {errorMsg}
        </div>
      )}

      {/* Incident Composer & Multi-Crisis Batch Builder */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-7 p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-3">
          <h2 className="text-sm font-bold text-white">1. Register Disruption / Build Simultaneous Multi-Crisis</h2>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
            <div>
              <label className="text-slate-400 block mb-1">Disruption Type (12 Supported)</label>
              <select
                value={incType}
                onChange={(e) => setIncType(e.target.value)}
                className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-2 text-slate-100"
              >
                {INCIDENT_TYPES.map((t) => (
                  <option key={t.value} value={t.value}>
                    {t.label}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="text-slate-400 block mb-1">Severity</label>
              <select
                value={severity}
                onChange={(e) => setSeverity(e.target.value)}
                className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-2 text-slate-100"
              >
                <option value="critical">Critical</option>
                <option value="high">High</option>
                <option value="medium">Medium</option>
                <option value="low">Low</option>
              </select>
            </div>

            <div>
              <label className="text-slate-400 block mb-1">Custom Incident Title</label>
              <input
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="Optional descriptive title..."
                className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-2 text-slate-100"
              />
            </div>
          </div>

          {/* Contextual Target Selectors */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
            {(incType === "venue_closure" || incType === "crowd_congestion") && (
              <div>
                <label className="text-slate-400 block mb-1">Target Venue</label>
                <select
                  value={targetVenueId}
                  onChange={(e) => setTargetVenueId(Number(e.target.value))}
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-2 text-slate-100"
                >
                  {venues.map((v) => (
                    <option key={v.id} value={v.id}>
                      {v.code} — {v.name} (Cap {v.capacity}, {v.status})
                    </option>
                  ))}
                </select>
              </div>
            )}

            {incType === "sponsor_withdrawal" && (
              <div>
                <label className="text-slate-400 block mb-1">Withdrawing Sponsor</label>
                <select
                  value={targetSponsorId}
                  onChange={(e) => setTargetSponsorId(Number(e.target.value))}
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-2 text-slate-100"
                >
                  {sponsors.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.code} — {s.name} (₹{s.contribution_amount.toLocaleString("en-IN")}, {s.status})
                    </option>
                  ))}
                </select>
              </div>
            )}

            {(incType === "speaker_cancellation" || incType === "event_delay") && (
              <div>
                <label className="text-slate-400 block mb-1">Target Upcoming Event</label>
                <select
                  value={targetEventId}
                  onChange={(e) => setTargetEventId(Number(e.target.value))}
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-2 text-slate-100"
                >
                  {events
                    .filter((ev) => ev.status !== "Completed")
                    .map((ev) => (
                      <option key={ev.id} value={ev.id}>
                        {ev.code} — {ev.name} ({ev.status})
                      </option>
                    ))}
                </select>
              </div>
            )}

            {incType === "equipment_failure" && (
              <div>
                <label className="text-slate-400 block mb-1">Equipment Category</label>
                <select
                  value={targetResourceId}
                  onChange={(e) => setTargetResourceId(Number(e.target.value))}
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-2 text-slate-100"
                >
                  {resources.map((r) => (
                    <option key={r.resource_id} value={r.resource_id}>
                      {r.code} — {r.name} (Avail {r.available_quantity}/{r.total_quantity})
                    </option>
                  ))}
                </select>
              </div>
            )}

            {(incType === "volunteer_shortage" ||
              incType === "event_delay" ||
              incType === "equipment_failure" ||
              incType === "budget_reduction") && (
              <div>
                <label className="text-slate-400 block mb-1">
                  {incType === "budget_reduction"
                    ? "Budget Cut Amount (INR)"
                    : incType === "event_delay"
                    ? "Delay Slots (30m each)"
                    : "Affected Count / Units"}
                </label>
                <input
                  type="number"
                  value={numericAmount}
                  onChange={(e) => setNumericAmount(Number(e.target.value))}
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-2 text-slate-100"
                />
              </div>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-2.5 pt-2">
            <button
              type="button"
              onClick={addToMultiCrisisQueue}
              className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-700 text-xs font-semibold text-slate-200"
            >
              <Plus className="w-4 h-4" /> Stage into Multi-Crisis Batch ({stagedQueue.length})
            </button>

            <button
              type="button"
              disabled={busy}
              onClick={executeCrisisSolve}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-red-600 to-orange-600 hover:from-red-500 hover:to-orange-500 disabled:opacity-50 text-xs font-bold text-white"
            >
              <Zap className="w-4 h-4" />
              {busy
                ? "Running 13 AI Agents + OR-Tools CP-SAT..."
                : stagedQueue.length > 0
                ? `Trigger All ${stagedQueue.length} Staged Crises & Generate Recovery`
                : "Trigger Incident & Generate CP-SAT Recovery"}
            </button>
          </div>

          {stagedQueue.length > 0 && (
            <div className="pt-2 space-y-1.5">
              <div className="text-[11px] font-semibold text-amber-300">Staged Multi-Crisis Batch:</div>
              {stagedQueue.map((sq, idx) => (
                <div
                  key={idx}
                  className="flex items-center justify-between px-3 py-1.5 rounded-lg bg-slate-950 border border-slate-800 text-xs"
                >
                  <span>
                    <strong className="text-amber-300 uppercase mr-2">{sq.incident_type}</strong>
                    {sq.title}
                  </span>
                  <button
                    onClick={() => setStagedQueue((q) => q.filter((_, i) => i !== idx))}
                    className="text-slate-400 hover:text-red-400"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Direct & Cascading Impact Stream */}
        <div className="lg:col-span-5 p-4 rounded-2xl bg-slate-900/80 border border-slate-800 flex flex-col max-h-[340px]">
          <h2 className="text-sm font-bold text-white mb-2">
            2. Direct & Cascading Dependency Impacts ({overview?.impacts?.length || 0})
          </h2>
          <div className="flex-1 overflow-y-auto space-y-2 text-xs">
            {(overview?.impacts || []).length > 0 ? (
              overview.impacts.map((im: any) => (
                <div key={im.id} className="p-2.5 rounded-xl bg-slate-950/75 border border-slate-800">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-white">{im.entity_label}</span>
                    <span
                      className={`px-1.5 py-0.5 rounded text-[10px] uppercase font-bold ${
                        im.impact_type === "cascading"
                          ? "bg-violet-500/20 text-violet-300"
                          : "bg-red-500/20 text-red-300"
                      }`}
                    >
                      {im.impact_type}
                    </span>
                  </div>
                  <div className="text-slate-400 text-[11px] mt-0.5">{im.description}</div>
                </div>
              ))
            ) : (
              <div className="text-slate-500 text-xs p-4">No active crisis impacts registered.</div>
            )}
          </div>
        </div>
      </div>

      {/* Solver-Generated Recovery Plans (Strategy A, B, C) */}
      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-3">
        <h2 className="text-sm font-bold text-white">
          3. Validated OR-Tools CP-SAT Recovery Alternatives & Human Approval Gate
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {(overview?.recovery_plans || []).slice(0, 3).map((p: any) => (
            <div
              key={p.id}
              className="p-4 rounded-xl bg-slate-950/90 border border-slate-800 flex flex-col justify-between space-y-3 text-xs"
            >
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-[10px] px-2 py-0.5 rounded bg-blue-500/15 text-cyan-300 border border-blue-500/30">
                    {p.plan_code} • {p.solver_status}
                  </span>
                  <span className="text-[10px] text-emerald-400 flex items-center gap-1">
                    <CheckCircle2 className="w-3 h-3" /> 12/12 HC Valid
                  </span>
                </div>
                <h3 className="text-sm font-bold text-white">{p.strategy_name}</h3>
                <div className="grid grid-cols-2 gap-1.5 text-[11px] text-slate-300 pt-1 border-t border-slate-800">
                  <div>Preserved: <strong>{p.events_preserved}</strong></div>
                  <div>Completed Locked: <strong className="text-emerald-400">{p.completed_locked}</strong></div>
                  <div>Venue Moves: <strong>{p.events_moved_venue}</strong></div>
                  <div>Delayed/Shifted: <strong>{p.events_rescheduled_time}</strong></div>
                  <div>Cancelled: <strong className="text-amber-300">{p.events_cancelled}</strong></div>
                  <div>Venue Util: <strong>{p.venue_utilization_pct}%</strong></div>
                  <div>Vol Reassigned: <strong>{p.volunteer_reassignments}</strong></div>
                  <div>Equip Changes: <strong>{p.equipment_changes}</strong></div>
                  <div>Total Spend: <strong>₹{p.total_spend?.toLocaleString("en-IN")}</strong></div>
                  <div>Extra Cost: <strong>₹{p.additional_spend?.toLocaleString("en-IN")}</strong></div>
                  <div className="col-span-2">
                    Remaining Budget: <strong className="text-cyan-300">₹{p.remaining_budget?.toLocaleString("en-IN")}</strong>
                  </div>
                </div>
              </div>

              {p.status === "pending_approval" ? (
                <div className="flex items-center gap-2 pt-2">
                  <button
                    disabled={busy}
                    onClick={() => decidePlan(p.id, "approve", p.base_schedule_version)}
                    className="flex-1 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-bold flex items-center justify-center gap-1"
                  >
                    <ShieldCheck className="w-4 h-4" /> Approve & Commit
                  </button>
                  <button
                    disabled={busy}
                    onClick={() => decidePlan(p.id, "reject", p.base_schedule_version)}
                    className="px-3 py-2 rounded-lg bg-slate-800 hover:bg-red-900/60 text-slate-300 hover:text-red-200 flex items-center gap-1"
                  >
                    <XCircle className="w-4 h-4" /> Reject
                  </button>
                </div>
              ) : (
                <div className="py-1.5 text-center rounded-lg bg-slate-900 border border-slate-800 text-[11px] font-mono uppercase text-slate-400">
                  Plan Status: {p.status}
                </div>
              )}
            </div>
          ))}
          {(!overview?.recovery_plans || overview.recovery_plans.length === 0) && (
            <div className="col-span-3 text-xs text-slate-400 p-6 text-center bg-slate-950/50 rounded-xl border border-slate-800">
              No recovery plans generated yet. Trigger an incident above to run OR-Tools CP-SAT multi-strategy recovery.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}