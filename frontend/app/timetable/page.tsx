"use client";

import React, { useMemo, useState } from "react";
import {
  Building2,
  CalendarRange,
  CheckCircle2,
  Lock,
  Trash2,
  UserCheck,
  UserMinus,
  Users,
} from "lucide-react";
import { usePlanner } from "@/hooks/usePlanner";
import { formatINR } from "@/services/api";

export default function TimetableAndStaffingPage() {
  const { state, busy, deleteEvent } = usePlanner();
  const [selectedEvent, setSelectedEvent] = useState<any>(null);
  const [volFilter, setVolFilter] = useState<"ALL" | "ASSIGNED" | "UNASSIGNED">("ALL");

  const venues: any[] = state?.venues || [];
  const schedule: any[] = state?.schedule || [];
  const roster: any[] = state?.workforce?.roster || [];

  const activeEv = useMemo(() => {
    if (selectedEvent) {
      return schedule.find((r) => r.event_id === selectedEvent.event_id) || schedule[0] || null;
    }
    return schedule.find((r) => r.event_id === "EVT-016") || schedule[0] || null;
  }, [selectedEvent, schedule]);

  const filteredVols = useMemo(() => {
    if (volFilter === "ASSIGNED") return roster.filter((w) => w.assigned_upcoming);
    if (volFilter === "UNASSIGNED") return roster.filter((w) => !w.assigned_upcoming && w.is_available);
    return roster;
  }, [roster, volFilter]);

  return (
    <div className="space-y-6">
      {/* Header */}
      <section className="glass-panel rounded-3xl p-5 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="text-[11px] font-mono uppercase tracking-wider text-cyan-300 flex items-center gap-1.5">
            <CalendarRange className="w-3.5 h-3.5" /> 10-ROOM × 84-SLOT VISUAL TIMETABLE &amp; WORKFORCE MATRIX
          </div>
          <h1 className="text-2xl font-extrabold text-white mt-0.5">
            Spatial Room Gantt &amp; 50-Volunteer Shift Allocation
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Zero overlapping room bookings, setup/teardown buffers respected, and completed morning events locked left of the Day-1 14:00 operational clock.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3 text-xs">
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-emerald-500/15 border border-emerald-400/30 text-emerald-300">
            <Lock className="w-3 h-3" /> Completed (Fixed)
          </span>
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-cyan-500/15 border border-cyan-400/30 text-cyan-200">
            Scheduled
          </span>
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-amber-500/20 border border-amber-400/40 text-amber-200">
            Moved / Rescheduled
          </span>
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-rose-500/15 border border-rose-400/30 text-rose-300">
            Closed Room
          </span>
        </div>
      </section>

      {/* Gantt Grid + Selected Event Inspector */}
      <section className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        <div className="xl:col-span-9 glass-panel rounded-3xl p-5 space-y-3 overflow-x-auto">
          <div className="min-w-[780px] space-y-2">
            {/* Day Axis Header */}
            <div className="grid grid-cols-12 items-center text-[11px] font-mono text-slate-400 pb-2 border-b border-white/[0.08]">
              <div className="col-span-3 uppercase tracking-wider">Room · Capacity · Cost</div>
              <div className="col-span-9 grid grid-cols-3 text-center">
                <span className="border-r border-white/[0.07] text-cyan-300">Day 1 (Slots 0–27)</span>
                <span className="border-r border-white/[0.07] text-cyan-300">Day 2 (Slots 28–55)</span>
                <span className="text-cyan-300">Day 3 (Slots 56–83)</span>
              </div>
            </div>

            {/* 10 Venue Rows */}
            {venues.map((v) => {
              const roomEvents = schedule.filter((r) => r.room_id === v.code && r.start_slot != null && r.status !== "Cancelled");
              const isClosed = v.status !== "open";
              return (
                <div
                  key={v.code}
                  className={`grid grid-cols-12 items-center gap-2 py-2 px-2.5 rounded-2xl border transition-colors ${
                    isClosed
                      ? "bg-rose-950/20 border-rose-500/30"
                      : "bg-slate-950/65 border-white/[0.05] hover:border-white/[0.12]"
                  }`}
                >
                  <div className="col-span-3 pr-2">
                    <div className="flex items-center gap-1.5">
                      <span className="font-mono text-xs font-bold text-cyan-300">{v.code}</span>
                      <span
                        className={`px-1.5 py-0.5 rounded text-[9px] font-mono font-bold uppercase ${
                          isClosed ? "bg-rose-500/25 text-rose-300" : "bg-emerald-500/15 text-emerald-300"
                        }`}
                      >
                        {v.status}
                      </span>
                    </div>
                    <div className="text-xs font-semibold text-white truncate" title={v.name}>
                      {v.name}
                    </div>
                    <div className="text-[10px] font-mono text-slate-400 tabular-nums">
                      {v.capacity} seats · {formatINR(v.operating_cost_inr)}/ev
                    </div>
                  </div>

                  {/* 84-Slot Timeline Track */}
                  <div className="col-span-9 h-11 rounded-xl bg-[#040917] border border-white/[0.06] relative overflow-hidden">
                    {/* Day dividers & Live Clock line at Slot 12 (14.28%) */}
                    <div className="absolute top-0 bottom-0 left-[33.33%] w-px bg-white/[0.08]" />
                    <div className="absolute top-0 bottom-0 left-[66.66%] w-px bg-white/[0.08]" />
                    <div
                      className="absolute top-0 bottom-0 w-[1.5px] bg-emerald-400/50 z-10"
                      style={{ left: `${(12 / 84) * 100}%` }}
                      title="Live Clock Slot 12 (Completed events left of line are fixed)"
                    />

                    {roomEvents.map((ev) => {
                      const leftPct = (ev.start_slot / 84) * 100;
                      const spanSlots = Math.max(2, (ev.end_slot ?? ev.start_slot + 3) - ev.start_slot);
                      const widthPct = Math.max(3.2, (spanSlots / 84) * 100);
                      const isSel = activeEv?.event_id === ev.event_id;

                      return (
                        <button
                          key={ev.event_id}
                          type="button"
                          onClick={() => setSelectedEvent(ev)}
                          style={{ left: `${leftPct}%`, width: `${widthPct}%` }}
                          title={`${ev.event_id}: ${ev.name} (${ev.slot}) · ${ev.attendees}/${v.capacity} seats`}
                          className={`absolute top-1.5 bottom-1.5 rounded-lg px-1.5 flex items-center gap-1 text-[10px] font-mono font-bold truncate transition-all z-20 ${
                            ev.status === "Completed"
                              ? "bg-emerald-500/30 border border-emerald-400/60 text-emerald-100"
                              : ev.status === "Moved"
                              ? "bg-amber-500/35 border border-amber-300 text-amber-100 shadow-md shadow-amber-500/20"
                              : "bg-cyan-500/25 border border-cyan-400/50 text-cyan-100"
                          } ${isSel ? "ring-2 ring-white scale-[1.03]" : "hover:brightness-125"}`}
                        >
                          {ev.status === "Completed" && <Lock className="w-2.5 h-2.5 shrink-0" />}
                          <span className="truncate">{ev.event_id.replace("EVT-0", "E")}</span>
                        </button>
                      );
                    })}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Selected Event Inspector */}
        <div className="xl:col-span-3 glass-panel rounded-3xl p-5 space-y-4 text-xs h-fit">
          {activeEv ? (
            <>
              <div className="flex items-start justify-between gap-2">
                <div>
                  <span className="font-mono text-cyan-300 font-bold">
                    {activeEv.event_id} · P{activeEv.priority} · {activeEv.category}
                  </span>
                  <h2 className="text-base font-bold text-white mt-1">{activeEv.name}</h2>
                </div>
                {activeEv.status !== "Completed" && (
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => deleteEvent(activeEv.id)}
                    title="Remove upcoming event & re-solve"
                    className="p-2 rounded-xl bg-slate-900 hover:bg-rose-600/80 border border-white/[0.08] text-slate-300 hover:text-white"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>

              <div className="p-3.5 rounded-2xl bg-slate-950/80 border border-white/[0.07] space-y-2 tabular-nums">
                <div className="flex justify-between">
                  <span className="text-slate-400">Status</span>
                  <span className="font-bold text-white">{activeEv.status}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Time Slot</span>
                  <span className="font-mono text-cyan-200">{activeEv.slot}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Room</span>
                  <span className="font-semibold text-white">
                    {activeEv.room_id ? `${activeEv.room_id} (${activeEv.room_capacity} seats)` : "Unassigned"}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Capacity Fit</span>
                  <span className="font-mono text-emerald-300">
                    {activeEv.attendees} / {activeEv.room_capacity || "—"} attendees
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Event + Room Cost</span>
                  <span className="font-mono font-bold text-white">
                    {activeEv.status === "Completed"
                      ? "Fixed (Paid)"
                      : `${formatINR(activeEv.event_cost_inr)} + ${formatINR(activeEv.room_cost_inr)} = ${formatINR(activeEv.total_cost_inr)}`}
                  </span>
                </div>
              </div>

              <div className="space-y-1.5">
                <div className="text-slate-400 font-semibold">
                  Assigned Volunteers ({activeEv.staffing?.assigned_count}/{activeEv.staffing?.required_count})
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {(activeEv.staffing?.volunteers || []).map((vc: string) => (
                    <span key={vc} className="px-2 py-1 rounded-lg bg-cyan-500/15 border border-cyan-400/30 font-mono text-[11px] text-cyan-200">
                      {vc}
                    </span>
                  ))}
                </div>
                <div className="flex flex-wrap gap-1 pt-1">
                  {(activeEv.staffing?.required_skills || []).map((sk: string) => (
                    <span key={sk} className="px-2 py-0.5 rounded bg-slate-900 text-slate-300 text-[10px]">
                      Skill: {sk}
                    </span>
                  ))}
                </div>
              </div>

              <div className="p-3 rounded-2xl bg-slate-950/70 border border-white/[0.06] text-[11px] text-slate-300 leading-relaxed">
                <div className="font-mono text-[10px] uppercase text-cyan-300 mb-1">Solver Placement Explanation</div>
                {activeEv.reason}
              </div>
            </>
          ) : (
            <div className="text-slate-400 py-10 text-center">Click any event block in the Gantt grid to inspect.</div>
          )}
        </div>
      </section>

      {/* 50-Volunteer Workforce Utilization & Unassigned Filter */}
      <section className="glass-panel rounded-3xl p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-base font-bold text-white flex items-center gap-2">
              <Users className="w-4 h-4 text-cyan-400" /> 50-Volunteer Workforce Shifts &amp; Unassigned Roster
            </h2>
            <p className="text-xs text-slate-400">
              Non-overlapping shift windows, skill-verified staffing, and transparent unassigned reserve tracking.
            </p>
          </div>

          <div className="flex items-center gap-1.5 p-1 rounded-xl bg-slate-950/80 border border-white/[0.07] text-xs">
            <button
              type="button"
              onClick={() => setVolFilter("ALL")}
              className={`px-3 py-1.5 rounded-lg font-semibold ${
                volFilter === "ALL" ? "bg-cyan-500/20 text-cyan-200 border border-cyan-400/30" : "text-slate-400"
              }`}
            >
              All ({roster.length})
            </button>
            <button
              type="button"
              onClick={() => setVolFilter("ASSIGNED")}
              className={`px-3 py-1.5 rounded-lg font-semibold flex items-center gap-1 ${
                volFilter === "ASSIGNED" ? "bg-emerald-500/20 text-emerald-200 border border-emerald-400/30" : "text-slate-400"
              }`}
            >
              <UserCheck className="w-3.5 h-3.5" /> Assigned ({state?.workforce?.assigned_upcoming_count ?? 0})
            </button>
            <button
              type="button"
              onClick={() => setVolFilter("UNASSIGNED")}
              className={`px-3 py-1.5 rounded-lg font-semibold flex items-center gap-1 ${
                volFilter === "UNASSIGNED" ? "bg-amber-500/20 text-amber-200 border border-amber-400/30" : "text-slate-400"
              }`}
            >
              <UserMinus className="w-3.5 h-3.5" /> Unassigned ({state?.workforce?.unassigned_upcoming_count ?? 0})
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 xl:grid-cols-5 gap-3 text-xs tabular-nums max-h-[420px] overflow-y-auto pr-1">
          {filteredVols.map((w) => {
            const pct = Math.min(100, (w.total_hours / Math.max(1, w.max_hours)) * 100);
            return (
              <div
                key={w.code}
                className={`p-3 rounded-2xl border space-y-2 ${
                  !w.is_available
                    ? "bg-rose-950/20 border-rose-500/30"
                    : w.assigned_upcoming
                    ? "bg-slate-950/75 border-white/[0.07]"
                    : "bg-amber-950/15 border-amber-400/25"
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-mono font-bold text-cyan-300">{w.code}</span>
                  <span
                    className={`px-1.5 py-0.5 rounded text-[9px] font-mono font-bold uppercase ${
                      !w.is_available
                        ? "bg-rose-500/20 text-rose-300"
                        : w.assigned_upcoming
                        ? "bg-emerald-500/15 text-emerald-300"
                        : "bg-amber-500/20 text-amber-300"
                    }`}
                  >
                    {!w.is_available ? "Unavailable" : w.assigned_upcoming ? "Assigned" : "Unassigned"}
                  </span>
                </div>
                <div className="font-semibold text-white truncate">{w.name}</div>
                <div>
                  <div className="flex justify-between text-[10px] text-slate-400 mb-1">
                    <span>Shift Load</span>
                    <span className="font-mono">{w.total_hours}h / {w.max_hours}h</span>
                  </div>
                  <div className="h-1.5 rounded-full bg-slate-900 overflow-hidden">
                    <div
                      className={`h-full rounded-full ${w.assigned_upcoming ? "bg-cyan-400" : "bg-amber-400/60"}`}
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
                <div className="text-[10px] font-mono text-slate-400 truncate">
                  Events: {(w.upcoming_events || []).join(", ") || "Reserve Standby"}
                </div>
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
}
