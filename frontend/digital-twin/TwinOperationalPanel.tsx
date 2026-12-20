"use client";

import React from "react";
import Link from "next/link";
import {
  AlertTriangle,
  Brain,
  CheckCircle2,
  Cpu,
  DollarSign,
  Eye,
  History,
  MapPin,
  MicOff,
  Play,
  RotateCcw,
  ShieldCheck,
  Users,
  Wrench,
} from "lucide-react";

export type TwinOpMode =
  | "overview"
  | "live_ops"
  | "crowd"
  | "venue"
  | "volunteer"
  | "equipment"
  | "crisis"
  | "ai"
  | "recovery"
  | "playback";

export default function TwinOperationalPanel({
  opMode,
  data,
  selectedVenue,
  selectedEvent,
  onSelectEvent,
  onSelectVenueById,
  previewPlanId,
  onSelectPreviewPlan,
  busy,
  onRunAction,
  selectedVersion,
  onSelectVersion,
  userRole,
}: {
  opMode: TwinOpMode;
  data: any;
  selectedVenue: any;
  selectedEvent: any;
  onSelectEvent: (ev: any) => void;
  onSelectVenueById: (vid: number) => void;
  previewPlanId: number | null;
  onSelectPreviewPlan: (pid: number | null) => void;
  busy: boolean;
  onRunAction: (action: string, extra?: any) => void;
  selectedVersion: number | null;
  onSelectVersion: (v: number) => void;
  userRole: string;
}) {
  if (!data) {
    return <div className="text-xs text-slate-400">Synchronizing live operational state...</div>;
  }

  // 1. AI 13-Agent Collaboration Network View
  if (opMode === "ai") {
    const agents = data.ai_agent_network || [];
    return (
      <div className="space-y-3 text-xs">
        <div className="flex items-center justify-between border-b border-slate-800 pb-2">
          <div>
            <h2 className="text-sm font-bold text-white flex items-center gap-1.5">
              <Brain className="w-4 h-4 text-violet-400" /> 13-Agent Intelligence Network
            </h2>
            <p className="text-[11px] text-slate-400">Live execution findings from backend `AgentRun` records (never fabricated).</p>
          </div>
          <button
            disabled={busy}
            onClick={() => onRunAction("run_ai")}
            className="px-2.5 py-1.5 rounded-lg bg-violet-600 hover:bg-violet-500 text-white font-bold text-[11px]"
          >
            {busy ? "Running..." : "Run 13 Agents"}
          </button>
        </div>

        {agents.length === 0 ? (
          <div className="p-3 rounded-xl bg-slate-950 border border-slate-800 text-slate-400">
            No agent execution recorded in this session yet. Click <strong>Run 13 Agents</strong> or trigger Crisis Recovery.
          </div>
        ) : (
          <div className="space-y-2">
            {agents.map((ag: any, idx: number) => (
              <div key={`${ag.agent_id}-${idx}`} className="p-2.5 rounded-xl bg-slate-950/80 border border-slate-800 space-y-1">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-white">{idx + 1}. {ag.agent_name}</span>
                  <span className={`px-1.5 py-0.5 rounded text-[10px] font-mono uppercase ${ag.status === "completed" ? "bg-emerald-500/20 text-emerald-300" : "bg-red-500/20 text-red-300"}`}>
                    {ag.status}
                  </span>
                </div>
                <p className="text-[11px] text-slate-300">{ag.recommendation}</p>
                <div className="text-[10px] font-mono text-cyan-400">
                  Source: {ag.inference_source} • Affected: {(ag.affected_entities || []).slice(0, 3).join(", ") || "Festival-wide"}
                </div>
              </div>
            ))}
          </div>
        )}
        <Link href="/explainable-ai" className="block text-center py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-cyan-300 font-semibold">
          Open Full Explainable AI Center -&gt;
        </Link>
      </div>
    );
  }

  // 2. Volunteer Operations Layer
  if (opMode === "volunteer") {
    const vl = data.volunteer_layer || {};
    return (
      <div className="space-y-3 text-xs">
        <h2 className="text-sm font-bold text-white flex items-center gap-1.5 border-b border-slate-800 pb-2">
          <Users className="w-4 h-4 text-cyan-400" /> Volunteer Operations Layer
        </h2>
        <div className="grid grid-cols-2 gap-2">
          <div className="p-2.5 rounded-xl bg-slate-950 border border-slate-800">
            <div className="text-slate-400">Assigned / Active</div>
            <div className="text-base font-bold text-emerald-300">{vl.assigned ?? 0} / {vl.available ?? 0}</div>
          </div>
          <div className="p-2.5 rounded-xl bg-slate-950 border border-slate-800">
            <div className="text-slate-400">Unassigned / Absent</div>
            <div className="text-base font-bold text-amber-300">{vl.unassigned_available ?? 0} / {vl.absent ?? 0}</div>
          </div>
        </div>
        <div className="space-y-1.5">
          {(vl.roster || []).map((w: any) => (
            <div key={w.id} className="p-2 rounded-lg bg-slate-950/75 border border-slate-800 flex items-center justify-between gap-2">
              <div>
                <div className="font-semibold text-white"><span className="font-mono text-cyan-400 mr-1">{w.code}</span>{w.name}</div>
                <div className="text-[10px] text-slate-400">{(w.skills || []).join(", ") || "General Ops"} • {w.workload_hours}h / 12h cap</div>
              </div>
              <span className={`px-1.5 py-0.5 rounded text-[10px] font-bold ${!w.is_available ? "bg-red-500/20 text-red-300" : w.assigned ? "bg-emerald-500/20 text-emerald-300" : "bg-slate-800 text-slate-300"}`}>
                {!w.is_available ? "ABSENT" : w.assigned ? "ASSIGNED" : "STANDBY"}
              </span>
            </div>
          ))}
        </div>
      </div>
    );
  }

  // 3. Equipment Operations Layer
  if (opMode === "equipment") {
    const eqs = data.equipment_layer || [];
    return (
      <div className="space-y-3 text-xs">
        <h2 className="text-sm font-bold text-white flex items-center gap-1.5 border-b border-slate-800 pb-2">
          <Wrench className="w-4 h-4 text-sky-400" /> Equipment Operations Layer
        </h2>
        <div className="space-y-2">
          {eqs.map((r: any) => (
            <div key={r.id} className="p-2.5 rounded-xl bg-slate-950/80 border border-slate-800 space-y-1">
              <div className="flex items-center justify-between">
                <span className="font-semibold text-white"><span className="font-mono text-cyan-400 mr-1">{r.code}</span>{r.name}</span>
                <span className={`px-1.5 py-0.5 rounded text-[10px] uppercase font-bold ${r.status === "faulty" ? "bg-red-500/20 text-red-300" : r.status === "reserved" ? "bg-blue-500/20 text-blue-300" : "bg-emerald-500/20 text-emerald-300"}`}>
                  {r.status}
                </span>
              </div>
              <div className="text-[11px] text-slate-400">
                Healthy: <strong className="text-white">{r.available_quantity}/{r.total_quantity}</strong> • Reserved: <strong>{r.reserved_quantity}</strong> • Faulty: <strong className="text-red-300">{r.faulty_quantity}</strong> • Condition: {r.condition_score}%
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  // 4. Crisis & Recovery Control Panel (Real Backend Mutations + Proposed vs Approved)
  if (opMode === "crisis" || opMode === "recovery") {
    const plans = data.proposed_recovery_plans || [];
    const incs = data.open_incidents || [];
    return (
      <div className="space-y-3 text-xs">
        <div className="flex items-center justify-between border-b border-slate-800 pb-2">
          <h2 className="text-sm font-bold text-white flex items-center gap-1.5">
            <AlertTriangle className="w-4 h-4 text-red-400" /> In-Twin Crisis &amp; OR-Tools Recovery
          </h2>
          <button
            disabled={busy}
            onClick={() => onRunAction("reset")}
            className="px-2 py-1 rounded bg-slate-800 hover:bg-slate-700 text-[10px] text-slate-200 flex items-center gap-1"
          >
            <RotateCcw className="w-3 h-3" /> Reset
          </button>
        </div>

        <div className="grid grid-cols-2 gap-1.5">
          <button disabled={busy} onClick={() => onRunAction("reduce_budget")} className="p-2 rounded-lg bg-amber-950/60 hover:bg-amber-900/60 border border-amber-500/40 text-left">
            <div className="font-bold text-amber-200 flex items-center gap-1"><DollarSign className="w-3 h-3" /> Cut Budget ₹5L-&gt;₹3.5L</div>
          </button>
          <button disabled={busy} onClick={() => onRunAction("close_venues")} className="p-2 rounded-lg bg-red-950/60 hover:bg-red-900/60 border border-red-500/40 text-left">
            <div className="font-bold text-red-200 flex items-center gap-1"><MapPin className="w-3 h-3" /> Close VEN-03 &amp; VEN-04</div>
          </button>
          <button disabled={busy} onClick={() => onRunAction("cancel_speaker")} className="p-2 rounded-lg bg-orange-950/60 hover:bg-orange-900/60 border border-orange-500/40 text-left">
            <div className="font-bold text-orange-200 flex items-center gap-1"><MicOff className="w-3 h-3" /> Cancel Speaker EVT-014</div>
          </button>
          <button disabled={busy} onClick={() => onRunAction("run_recovery")} className="p-2 rounded-lg bg-violet-950/70 hover:bg-violet-900/70 border border-violet-500/50 text-left">
            <div className="font-bold text-violet-200 flex items-center gap-1"><Cpu className="w-3 h-3" /> Run CP-SAT Recovery</div>
          </button>
        </div>

        <div>
          <div className="text-[11px] font-bold text-slate-300 mb-1">Active Incidents ({incs.length})</div>
          {incs.length === 0 ? (
            <div className="text-[11px] text-emerald-300">Zero open crises — festival operating nominally.</div>
          ) : (
            <div className="space-y-1">
              {incs.map((inc: any) => (
                <div key={inc.id} className="p-2 rounded-lg bg-red-950/35 border border-red-500/35 text-red-200">
                  <span className="font-mono font-bold mr-1">{inc.code}</span> {inc.title}
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="space-y-2">
          <div className="text-[11px] font-bold text-yellow-300">
            Validated Recovery Strategies (Proposed — Pending Approval: {plans.length})
          </div>
          {plans.map((p: any) => (
            <div key={p.plan_id} className={`p-3 rounded-xl border space-y-1.5 ${previewPlanId === p.plan_id ? "bg-amber-950/40 border-yellow-400" : "bg-slate-950 border-slate-800"}`}>
              <div className="flex items-center justify-between">
                <span className="font-bold text-white">{p.strategy_name}</span>
                <span className="text-[10px] font-mono text-emerald-300">{p.solver_status}</span>
              </div>
              <div className="grid grid-cols-2 gap-1 text-[11px] text-slate-300">
                <span>Preserved: <strong>{p.events_preserved}/30</strong></span>
                <span>Moved / Cancelled: <strong>{p.events_moved_venue} / {p.events_cancelled}</strong></span>
                <span>Spend: <strong>₹{p.total_spend?.toLocaleString("en-IN")}</strong></span>
                <span>Remaining: <strong className="text-emerald-300">₹{p.remaining_budget?.toLocaleString("en-IN")}</strong></span>
              </div>
              <div className="flex gap-1.5 pt-1">
                <button
                  onClick={() => onSelectPreviewPlan(previewPlanId === p.plan_id ? null : p.plan_id)}
                  className="flex-1 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-yellow-200 font-semibold"
                >
                  {previewPlanId === p.plan_id ? "Hide 3D Preview" : "Preview in 3D"}
                </button>
                <button
                  disabled={busy}
                  onClick={() => onRunAction("approve_plan", p)}
                  className="flex-1 py-1.5 rounded-lg bg-gradient-to-r from-blue-600 to-violet-600 hover:from-blue-500 hover:to-violet-500 text-white font-bold flex items-center justify-center gap-1"
                >
                  <ShieldCheck className="w-3.5 h-3.5" /> Approve ({userRole})
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  // 5. Historical Playback & Time Travel Timeline
  if (opMode === "playback") {
    const versions = data.available_versions || [];
    const timeline = data.recovery_timeline || [];
    return (
      <div className="space-y-3 text-xs">
        <h2 className="text-sm font-bold text-white flex items-center gap-1.5 border-b border-slate-800 pb-2">
          <History className="w-4 h-4 text-violet-400" /> Digital Twin Time Travel &amp; Audit History
        </h2>
        <div className="space-y-1.5">
          <div className="text-[11px] font-semibold text-slate-300">Stored Schedule Versions ({versions.length})</div>
          {versions.map((sv: any) => (
            <button
              key={sv.version_number}
              onClick={() => onSelectVersion(sv.version_number)}
              className={`w-full text-left p-2.5 rounded-xl border ${
                (selectedVersion ?? data.schedule_version) === sv.version_number
                  ? "bg-violet-950/50 border-violet-400 text-white"
                  : "bg-slate-950 border-slate-800 text-slate-300 hover:border-slate-700"
              }`}
            >
              <div className="flex items-center justify-between">
                <span className="font-mono font-bold text-cyan-300">Schedule v{sv.version_number}</span>
                <span className="text-[10px] text-slate-400">by {sv.created_by_role}</span>
              </div>
              <div className="text-[11px] mt-0.5">{sv.notes}</div>
            </button>
          ))}
        </div>

        <div className="space-y-1.5 pt-2 border-t border-slate-800">
          <div className="text-[11px] font-semibold text-slate-300">Chronological Operational Replay</div>
          {timeline.map((item: any, idx: number) => (
            <div key={idx} className="p-2 rounded-lg bg-slate-950/80 border border-slate-800">
              <div className="flex items-center justify-between text-[10px] font-mono text-cyan-400 uppercase">
                <span>{item.kind}</span>
                <span>{item.actor || item.status || ""}</span>
              </div>
              <div className="text-[11px] text-slate-200 mt-0.5">{item.title}</div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  // 6. Default: Contextual Venue & Clickable Event Operational Inspector
  return selectedVenue ? (
    <div className="space-y-4 text-xs">
      <div className="flex items-start justify-between border-b border-slate-800 pb-3">
        <div>
          <div className="font-mono text-cyan-400">{selectedVenue.code} • {selectedVenue.zone}</div>
          <h2 className="text-base font-bold text-white">{selectedVenue.name}</h2>
          <div className="text-slate-400 mt-0.5">
            {selectedVenue.venue_type} • State:{" "}
            <strong className="text-cyan-300 uppercase">{(selectedVenue.operational_state || selectedVenue.status).replace(/_/g, " ")}</strong>
          </div>
        </div>
        <span className={`px-2 py-0.5 rounded text-[11px] font-bold uppercase ${selectedVenue.status === "open" ? "bg-emerald-500/20 text-emerald-300 border border-emerald-500/30" : "bg-red-500/20 text-red-300 border border-red-500/30"}`}>
          {selectedVenue.status}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-2">
        <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-2.5">
          <div className="text-slate-400 flex items-center gap-1"><Users className="w-3.5 h-3.5 text-cyan-400" /> Occupancy (Demo/QR)</div>
          <div className="text-base font-bold text-white mt-0.5">{selectedVenue.live_occupancy} / {selectedVenue.capacity}</div>
          <div className="text-[11px] text-cyan-300">{selectedVenue.occupancy_pct}% • Cost ₹{(selectedVenue.operating_cost ?? 0).toLocaleString("en-IN")}/day</div>
        </div>
        <div className="bg-slate-950/70 border border-slate-800 rounded-xl p-2.5">
          <div className="text-slate-400 flex items-center gap-1"><Eye className="w-3.5 h-3.5 text-violet-400" /> Staffing &amp; Gear</div>
          <div className="text-base font-bold text-white mt-0.5">{selectedVenue.volunteer_shifts_assigned} Shifts</div>
          <div className="text-[11px] text-violet-300">{selectedVenue.allocated_equipment_types?.length || 0} Equip Pools</div>
        </div>
      </div>

      {selectedVenue.active_incidents?.length > 0 && (
        <div className="bg-red-950/50 border border-red-500/40 rounded-xl p-3 space-y-1">
          <div className="font-bold text-red-300 flex items-center gap-1.5"><AlertTriangle className="w-4 h-4" /> Direct Crisis Incident Alert</div>
          {selectedVenue.active_incidents.map((inc: any) => (
            <div key={inc.id} className="text-red-200"><span className="font-mono">{inc.code}:</span> {inc.title}</div>
          ))}
        </div>
      )}

      {selectedEvent && (
        <div className="p-3 rounded-xl bg-blue-950/40 border border-cyan-500/40 space-y-1">
          <div className="flex items-center justify-between">
            <span className="font-mono font-bold text-cyan-300">Selected Event: {selectedEvent.code}</span>
            <button onClick={() => onSelectEvent(null)} className="text-[10px] text-slate-400 hover:text-white">Close</button>
          </div>
          <div className="font-bold text-white">{selectedEvent.name}</div>
          <div className="text-[11px] text-slate-300">
            Status: <strong>{selectedEvent.status}</strong> • Time: {selectedEvent.time_label} • Attendance: {selectedEvent.expected_attendees} ({selectedEvent.checked_in_count} checked in)
          </div>
          <div className="text-[11px] text-slate-400">
            Required Volunteers: {selectedEvent.required_volunteers} • Budget: ₹{(selectedEvent.budget_allocation ?? 0).toLocaleString("en-IN")} • Priority P{selectedEvent.priority}
          </div>
        </div>
      )}

      <div>
        <div className="font-semibold text-slate-300 mb-1.5">Accessibility &amp; Equipment</div>
        <div className="flex flex-wrap gap-1">
          {(selectedVenue.accessibility_features || []).map((f: string) => (
            <span key={f} className="px-2 py-0.5 rounded bg-teal-500/10 border border-teal-500/30 text-[10px] text-teal-300">{f.replace(/_/g, " ")}</span>
          ))}
          {(selectedVenue.allocated_equipment_types || []).map((eq: string) => (
            <span key={eq} className="px-2 py-0.5 rounded bg-blue-500/10 border border-blue-500/25 text-[10px] text-blue-300">{eq}</span>
          ))}
        </div>
      </div>

      <div>
        <div className="font-semibold text-slate-300 mb-1.5">Synchronized Venue Events ({selectedVenue.events?.length || 0}) — Click to inspect</div>
        <div className="space-y-1.5">
          {(selectedVenue.events || []).map((ev: any) => (
            <button
              key={ev.id}
              onClick={() => onSelectEvent(ev)}
              className={`w-full text-left p-2.5 rounded-xl border ${ev.recently_relocated ? "bg-violet-950/35 border-violet-500/50" : ev.crisis_impact === "direct" ? "bg-red-950/30 border-red-500/40" : "bg-slate-950/60 border-slate-800 hover:border-cyan-500/40"}`}
            >
              <div className="flex items-center justify-between">
                <span className="font-mono text-cyan-400">{ev.code}</span>
                <span className="px-1.5 py-0.5 rounded bg-slate-800 text-[10px] text-slate-200">{ev.status}</span>
              </div>
              <div className="font-semibold text-white mt-0.5">{ev.name}</div>
              <div className="text-[11px] text-slate-400 flex justify-between mt-0.5">
                <span>{ev.time_label}</span>
                <span>{ev.expected_attendees} attendees</span>
              </div>
            </button>
          ))}
          {(!selectedVenue.events || selectedVenue.events.length === 0) && (
            <div className="text-slate-500 italic">No active events assigned to this venue.</div>
          )}
        </div>
      </div>
    </div>
  ) : (
    <div className="text-xs text-slate-400">Select a 3D campus venue building to inspect telemetry.</div>
  );
}
