"use client";

import React, { useMemo, useState } from "react";
import {
  CalendarRange,
  Lock,
  Plus,
  Trash2,
  UserCheck,
  UserMinus,
  Users,
} from "lucide-react";
import { usePlanner } from "@/hooks/usePlanner";
import { formatINR } from "@/services/api";
import AddEventModal from "@/components/pipeline/AddEventModal";

export default function TimetableAndStaffingPage() {
  const { state, busy, addEvent, deleteEvent } = usePlanner();
  const [showAddEventModal, setShowAddEventModal] = useState<boolean>(false);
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
      {/* Jewel Royal-Indigo Header */}
      <section className="hero-jewel rounded-3xl p-5 sm:p-6 text-white flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="text-[11px] font-mono font-bold uppercase tracking-wider text-cyan-200 flex items-center gap-1.5">
            <CalendarRange className="w-3.5 h-3.5" /> 10-ROOM × 84-SLOT VISUAL TIMETABLE &amp; WORKFORCE MATRIX
          </div>
          <h1 className="text-2xl font-extrabold text-white mt-0.5">
            Spatial Room Gantt &amp; 50-Volunteer Shift Allocation
          </h1>
          <p className="text-xs text-indigo-100/90 mt-1">
            Zero overlapping room bookings, setup/teardown buffers respected, and completed morning events locked left of the Day-1 14:00 operational clock.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 text-xs font-bold">
          <button
            type="button"
            onClick={() => setShowAddEventModal(true)}
            className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-cyan-300 hover:bg-cyan-200 text-slate-950 font-extrabold shadow-md transition-colors"
          >
            <Plus className="w-3.5 h-3.5" /> Add Event
          </button>
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-emerald-400 text-slate-950">
            <Lock className="w-3 h-3" /> Completed (Fixed)
          </span>
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white text-indigo-900">
            Scheduled
          </span>
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-amber-300 text-slate-950">
            Moved / Rescheduled
          </span>
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-rose-500 text-white">
            Closed Room
          </span>
        </div>
      </section>

      {/* Pure White Gantt Panel + Selected Event Inspector */}
      <section className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        <div className="xl:col-span-9 surface-panel rounded-3xl p-5 space-y-3 overflow-x-auto">
          <div className="min-w-[780px] space-y-2">
            {/* Day Axis Header */}
            <div className="grid grid-cols-12 items-center text-[11px] font-mono font-bold text-slate-600 pb-2.5 border-b border-slate-200">
              <div className="col-span-3 uppercase tracking-wider">Room · Capacity · Cost</div>
              <div className="col-span-9 grid grid-cols-3 text-center">
                <span className="border-r border-slate-200 text-indigo-700">Day 1 (Slots 0–27)</span>
                <span className="border-r border-slate-200 text-indigo-700">Day 2 (Slots 28–55)</span>
                <span className="text-indigo-700">Day 3 (Slots 56–83)</span>
              </div>
            </div>

            {/* 10 Venue Rows */}
            {venues.map((v, idx) => {
              const roomEvents = schedule.filter((r) => r.room_id === v.code && r.start_slot != null && r.status !== "Cancelled");
              const isClosed = v.status !== "open";
              return (
                <div
                  key={v.code}
                  className={`grid grid-cols-12 items-center gap-2 py-2 px-3 rounded-2xl border transition-colors ${
                    isClosed
                      ? "bg-rose-50/90 border-rose-300"
                      : idx % 2 === 0
                      ? "bg-slate-50/80 border-slate-200/90 hover:border-indigo-300"
                      : "bg-white border-slate-200/90 hover:border-indigo-300"
                  }`}
                >
                  <div className="col-span-3 pr-2">
                    <div className="flex items-center gap-1.5">
                      <span className="font-mono text-xs font-extrabold text-indigo-700">{v.code}</span>
                      <span
                        className={`px-1.5 py-0.5 rounded text-[9px] font-mono font-bold uppercase ${
                          isClosed ? "bg-rose-600 text-white" : "bg-emerald-100 text-emerald-800 border border-emerald-300"
                        }`}
                      >
                        {v.status}
                      </span>
                    </div>
                    <div className="text-xs font-bold text-slate-900 truncate" title={v.name}>
                      {v.name}
                    </div>
                    <div className="text-[10px] font-mono text-slate-500 tabular-nums">
                      {v.capacity} seats · {formatINR(v.operating_cost_inr)}/ev
                    </div>
                  </div>

                  {/* 84-Slot Timeline Track */}
                  <div className={`col-span-9 h-11 rounded-xl border relative overflow-hidden ${isClosed ? "bg-rose-100/60 border-rose-200" : "bg-slate-100 border-slate-200/90"}`}>
                    <div className="absolute top-0 bottom-0 left-[33.33%] w-px bg-slate-300" />
                    <div className="absolute top-0 bottom-0 left-[66.66%] w-px bg-slate-300" />
                    <div
                      className="absolute top-0 bottom-0 w-[2px] bg-emerald-600 z-10"
                      style={{ left: `${(12 / 84) * 100}%` }}
                      title="Live Clock Slot 12 (Completed events left of line are fixed)"
                    />

                    {roomEvents.map((ev) => {
                      const leftPct = (ev.start_slot / 84) * 100;
                      const spanSlots = Math.max(2, (ev.end_slot ?? ev.start_slot + 3) - ev.start_slot);
                      const widthPct = Math.max(3.4, (spanSlots / 84) * 100);
                      const isSel = activeEv?.event_id === ev.event_id;

                      return (
                        <button
                          key={ev.event_id}
                          type="button"
                          onClick={() => setSelectedEvent(ev)}
                          style={{ left: `${leftPct}%`, width: `${widthPct}%` }}
                          title={`${ev.event_id}: ${ev.name} (${ev.slot}) · ${ev.attendees}/${v.capacity} seats`}
                          className={`absolute top-1.5 bottom-1.5 rounded-lg px-1.5 flex items-center gap-1 text-[10px] font-mono font-extrabold truncate transition-all z-20 shadow-sm ${
                            ev.status === "Completed"
                              ? "bg-emerald-600 text-white"
                              : ev.status === "Moved"
                              ? "bg-amber-500 text-white"
                              : "bg-indigo-600 text-white"
                          } ${isSel ? "ring-2 ring-slate-900 scale-[1.04]" : "hover:brightness-110"}`}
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
        <div className="xl:col-span-3 surface-panel rounded-3xl p-5 space-y-4 text-xs h-fit border-t-4 border-t-indigo-600">
          {activeEv ? (
            <>
              <div className="flex items-start justify-between gap-2">
                <div>
                  <span className="font-mono text-indigo-700 font-extrabold">
                    {activeEv.event_id} · P{activeEv.priority} · {activeEv.category}
                  </span>
                  <h2 className="text-base font-extrabold text-slate-900 mt-1">{activeEv.name}</h2>
                </div>
                {activeEv.status !== "Completed" && (
                  <button
                    type="button"
                    disabled={busy}
                    onClick={() => deleteEvent(activeEv.id)}
                    title="Remove upcoming event & re-solve"
                    className="p-2 rounded-xl bg-rose-50 hover:bg-rose-600 border border-rose-200 text-rose-700 hover:text-white transition-colors"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>

              <div className="p-3.5 rounded-2xl surface-well space-y-2 tabular-nums">
                <div className="flex justify-between">
                  <span className="text-slate-500 font-medium">Status</span>
                  <span className="font-extrabold text-slate-900">{activeEv.status}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500 font-medium">Time Slot</span>
                  <span className="font-mono font-bold text-indigo-700">{activeEv.slot}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500 font-medium">Room</span>
                  <span className="font-bold text-slate-900">
                    {activeEv.room_id ? `${activeEv.room_id} (${activeEv.room_capacity} seats)` : "Unassigned"}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500 font-medium">Capacity Fit</span>
                  <span className="font-mono font-bold text-emerald-700">
                    {activeEv.attendees} / {activeEv.room_capacity || "—"} attendees
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-500 font-medium">Event + Room Cost</span>
                  <span className="font-mono font-extrabold text-slate-900">
                    {activeEv.status === "Completed"
                      ? "Fixed (Paid)"
                      : `${formatINR(activeEv.event_cost_inr)} + ${formatINR(activeEv.room_cost_inr)} = ${formatINR(activeEv.total_cost_inr)}`}
                  </span>
                </div>
              </div>

              <div className="space-y-1.5">
                <div className="text-slate-600 font-bold">
                  Assigned Volunteers ({activeEv.staffing?.assigned_count}/{activeEv.staffing?.required_count})
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {(activeEv.staffing?.volunteers || []).map((vc: string) => (
                    <span key={vc} className="px-2.5 py-1 rounded-lg bg-indigo-50 border border-indigo-200 font-mono font-bold text-[11px] text-indigo-800">
                      {vc}
                    </span>
                  ))}
                </div>
                <div className="flex flex-wrap gap-1 pt-1">
                  {(activeEv.staffing?.required_skills || []).map((sk: string) => (
                    <span key={sk} className="px-2 py-0.5 rounded bg-slate-100 border border-slate-200 text-slate-700 font-medium text-[10px]">
                      Skill: {sk}
                    </span>
                  ))}
                </div>
              </div>

              <div className="p-3 rounded-2xl bg-indigo-50/70 border border-indigo-200 text-[11px] text-slate-700 leading-relaxed">
                <div className="font-mono text-[10px] font-bold uppercase text-indigo-700 mb-1">Solver Placement Explanation</div>
                {activeEv.reason}
              </div>
            </>
          ) : (
            <div className="text-slate-500 py-10 text-center">Click any event block in the Gantt grid to inspect.</div>
          )}
        </div>
      </section>

      {/* 50-Volunteer Workforce Roster */}
      <section className="surface-panel rounded-3xl p-5 sm:p-6 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-base sm:text-lg font-extrabold text-slate-900 flex items-center gap-2">
              <Users className="w-5 h-5 text-indigo-600" /> 50-Volunteer Workforce Shifts &amp; Unassigned Roster
            </h2>
            <p className="text-xs text-slate-500">
              Non-overlapping shift windows, skill-verified staffing, and transparent unassigned reserve tracking.
            </p>
          </div>

          <div className="flex items-center gap-1.5 p-1 rounded-xl bg-slate-100 border border-slate-200 text-xs">
            <button
              type="button"
              onClick={() => setVolFilter("ALL")}
              className={`px-3 py-1.5 rounded-lg font-bold ${
                volFilter === "ALL" ? "bg-indigo-600 text-white shadow-sm" : "text-slate-600 hover:text-slate-900"
              }`}
            >
              All ({roster.length})
            </button>
            <button
              type="button"
              onClick={() => setVolFilter("ASSIGNED")}
              className={`px-3 py-1.5 rounded-lg font-bold flex items-center gap-1 ${
                volFilter === "ASSIGNED" ? "bg-emerald-600 text-white shadow-sm" : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <UserCheck className="w-3.5 h-3.5" /> Assigned ({state?.workforce?.assigned_upcoming_count ?? 0})
            </button>
            <button
              type="button"
              onClick={() => setVolFilter("UNASSIGNED")}
              className={`px-3 py-1.5 rounded-lg font-bold flex items-center gap-1 ${
                volFilter === "UNASSIGNED" ? "bg-amber-500 text-white shadow-sm" : "text-slate-600 hover:text-slate-900"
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
                className={`p-3.5 rounded-2xl border space-y-2 ${
                  !w.is_available
                    ? "bg-rose-50 border-rose-200"
                    : w.assigned_upcoming
                    ? "surface-well"
                    : "bg-amber-50/80 border-amber-300"
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-mono font-extrabold text-indigo-700">{w.code}</span>
                  <span
                    className={`px-1.5 py-0.5 rounded text-[9px] font-mono font-bold uppercase ${
                      !w.is_available
                        ? "bg-rose-600 text-white"
                        : w.assigned_upcoming
                        ? "bg-emerald-100 text-emerald-800 border border-emerald-300"
                        : "bg-amber-200 text-amber-900"
                    }`}
                  >
                    {!w.is_available ? "Unavailable" : w.assigned_upcoming ? "Assigned" : "Unassigned"}
                  </span>
                </div>
                <div className="font-bold text-slate-900 truncate">{w.name}</div>
                <div>
                  <div className="flex justify-between text-[10px] font-medium text-slate-500 mb-1">
                    <span>Shift Load</span>
                    <span className="font-mono font-bold text-slate-700">{w.total_hours}h / {w.max_hours}h</span>
                  </div>
                  <div className="h-1.5 rounded-full bg-white border border-slate-200 overflow-hidden">
                    <div
                      className={`h-full rounded-full ${w.assigned_upcoming ? "bg-indigo-600" : "bg-amber-500"}`}
                      style={{ width: `${pct}%` }}
                    />
                  </div>
                </div>
                <div className="text-[10px] font-mono text-slate-600 truncate">
                  Events: {(w.upcoming_events || []).join(", ") || "Reserve Standby"}
                </div>
              </div>
            );
          })}
        </div>
      </section>

      <AddEventModal
        open={showAddEventModal}
        busy={busy}
        venues={venues}
        existingCodes={schedule.map((r: any) => r.event_id)}
        remainingFunds={Number(state?.financials?.remaining_funds_inr ?? 0)}
        onClose={() => setShowAddEventModal(false)}
        onAddEvent={addEvent}
      />
    </div>
  );
}
