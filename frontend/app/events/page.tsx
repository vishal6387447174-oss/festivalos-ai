"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Calendar, GitBranch, Lock, Plus, Search } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function EventManagementPage() {
  const [events, setEvents] = useState<any[]>([]);
  const [deps, setDeps] = useState<any[]>([]);
  const [viewMode, setViewMode] = useState<"cards" | "gantt" | "calendar">("cards");
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [selectedEv, setSelectedEv] = useState<any>(null);
  const [showCreate, setShowCreate] = useState(false);

  const [newCode, setNewCode] = useState("EVT-031");
  const [newName, setNewName] = useState("Autonomous Edge Robotics Sprint");
  const [newCat, setNewCat] = useState("Robotics");
  const [newAtt, setNewAtt] = useState(250);
  const [newBudget, setNewBudget] = useState(7500);
  const [msg, setMsg] = useState<string | null>(null);

  const loadEvents = useCallback(async () => {
    const res = await apiFetch("/api/events");
    setEvents(res.events || []);
    setDeps(res.dependencies || []);
    if (res.events?.length && !selectedEv) setSelectedEv(res.events[0]);
  }, [selectedEv]);

  useEffect(() => {
    loadEvents();
  }, [loadEvents]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch("/api/events", {
        method: "POST",
        body: JSON.stringify({
          code: newCode,
          name: newName,
          category: newCat,
          priority: 3,
          expected_attendees: newAtt,
          duration_minutes: 90,
          budget_allocation: newBudget,
          required_skills: ["Tech Support"],
          accessibility_requirements: ["wheelchair_access"],
        }),
      });
      setShowCreate(false);
      setMsg(`Created event ${newCode}! Run Festival Planner CP-SAT to assign venue & shift slots.`);
      await loadEvents();
    } catch (err: any) {
      setMsg(err.message);
    }
  };

  const filtered = events.filter((ev) => {
    const matchText =
      ev.name.toLowerCase().includes(search.toLowerCase()) ||
      ev.code.toLowerCase().includes(search.toLowerCase()) ||
      ev.category.toLowerCase().includes(search.toLowerCase());
    const matchSt = statusFilter === "ALL" || ev.status === statusFilter;
    return matchText && matchSt;
  });

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <Calendar className="w-5 h-5 text-cyan-400" /> Festival &amp; Event Management ({events.length} Events)
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Calendar, Gantt timeline, dependency graph, and full 20-attribute event profiles. Completed events are immutable under HC-12.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <div className="flex bg-slate-900 border border-slate-800 rounded-lg p-0.5 text-xs">
            {(["cards", "gantt", "calendar"] as const).map((m) => (
              <button
                key={m}
                onClick={() => setViewMode(m)}
                className={`px-3 py-1.5 rounded-md capitalize ${
                  viewMode === m ? "bg-blue-600 text-white font-semibold" : "text-slate-400 hover:text-white"
                }`}
              >
                {m === "gantt" ? "Timeline / Gantt" : m}
              </button>
            ))}
          </div>

          <button
            onClick={() => setShowCreate(!showCreate)}
            className="flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-xs font-bold text-white"
          >
            <Plus className="w-4 h-4" /> New Event
          </button>
        </div>
      </div>

      {msg && (
        <div className="p-3 rounded-xl bg-blue-950/60 border border-blue-500/40 text-xs text-cyan-200">{msg}</div>
      )}

      {showCreate && (
        <form onSubmit={handleCreate} className="p-4 rounded-2xl bg-slate-900 border border-blue-500/40 grid grid-cols-1 sm:grid-cols-5 gap-3 text-xs">
          <input value={newCode} onChange={(e) => setNewCode(e.target.value)} placeholder="Code (EVT-031)" className="bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-2 text-white" required />
          <input value={newName} onChange={(e) => setNewName(e.target.value)} placeholder="Event Name" className="bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-2 text-white sm:col-span-2" required />
          <input type="number" value={newAtt} onChange={(e) => setNewAtt(Number(e.target.value))} placeholder="Attendees" className="bg-slate-950 border border-slate-700 rounded-lg px-2.5 py-2 text-white" required />
          <button type="submit" className="bg-emerald-600 hover:bg-emerald-500 text-white font-bold rounded-lg px-3 py-2">
            Create Planned Event
          </button>
        </form>
      )}

      {/* Search, Filters & Dependency Chain Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/75 border border-slate-800 rounded-xl p-3 text-xs">
        <div className="flex items-center gap-2 flex-1 min-w-[220px]">
          <Search className="w-4 h-4 text-slate-400" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Filter by event code, title, category..."
            className="bg-transparent text-white focus:outline-none w-full"
          />
        </div>
        <div className="flex flex-wrap items-center gap-1.5">
          {["ALL", "Completed", "Scheduled", "Delayed", "Planned", "Cancelled"].map((st) => (
            <button
              key={st}
              onClick={() => setStatusFilter(st)}
              className={`px-2.5 py-1 rounded-md border ${
                statusFilter === st
                  ? "bg-blue-600/25 border-blue-500 text-cyan-300 font-semibold"
                  : "bg-slate-950 border-slate-800 text-slate-400"
              }`}
            >
              {st}
            </button>
          ))}
        </div>
      </div>

      {/* Dependency Visualization Strip */}
      <div className="p-3 rounded-xl bg-slate-900/60 border border-slate-800 text-xs flex flex-wrap items-center gap-2">
        <span className="text-slate-400 font-semibold flex items-center gap-1">
          <GitBranch className="w-3.5 h-3.5 text-violet-400" /> Active Dependency Chains (HC-09):
        </span>
        {deps.map((d) => (
          <span key={d.id} className="px-2.5 py-0.5 rounded-full bg-violet-500/15 border border-violet-500/30 font-mono text-violet-200">
            {d.prereq_code} → {d.dependent_code}
          </span>
        ))}
      </div>

      {/* Main Content + Detail Inspector */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-8">
          {viewMode === "cards" && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 max-h-[580px] overflow-y-auto pr-1">
              {filtered.map((ev) => (
                <div
                  key={ev.id}
                  onClick={() => setSelectedEv(ev)}
                  className={`cursor-pointer p-3.5 rounded-xl border text-xs transition-all ${
                    selectedEv?.id === ev.id
                      ? "bg-blue-950/35 border-cyan-400"
                      : "bg-slate-900/80 border-slate-800 hover:border-slate-700"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-cyan-400 font-bold">
                      {ev.code} • P{ev.priority}
                    </span>
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                        ev.status === "Completed"
                          ? "bg-emerald-500/20 text-emerald-300"
                          : ev.status === "Cancelled"
                          ? "bg-red-500/20 text-red-300"
                          : ev.status === "Delayed"
                          ? "bg-amber-500/20 text-amber-300"
                          : "bg-blue-500/20 text-blue-300"
                      }`}
                    >
                      {ev.immutable_completed && <Lock className="w-2.5 h-2.5 inline mr-1" />}
                      {ev.status}
                    </span>
                  </div>
                  <div className="font-bold text-white text-sm mt-1">{ev.name}</div>
                  <div className="text-slate-400 mt-1 flex justify-between">
                    <span>{ev.venue_name}</span>
                    <span>{ev.time_label}</span>
                  </div>
                  <div className="text-[11px] text-slate-400 mt-1 flex justify-between">
                    <span>{ev.expected_attendees} attendees</span>
                    <span>₹{ev.budget_allocation.toLocaleString("en-IN")}</span>
                  </div>
                </div>
              ))}
            </div>
          )}

          {viewMode === "gantt" && (
            <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2 max-h-[580px] overflow-y-auto text-xs">
              <div className="flex justify-between text-[10px] font-mono text-slate-400 border-b border-slate-800 pb-1">
                <span>Event</span>
                <span>Day 1 (0..27) | Day 2 (28..55) | Day 3 (56..83)</span>
              </div>
              {filtered.map((ev) => {
                const leftPct = ev.start_slot != null ? (ev.start_slot / 84) * 100 : 0;
                const widthPct =
                  ev.start_slot != null && ev.end_slot != null
                    ? Math.max(2.5, ((ev.end_slot - ev.start_slot) / 84) * 100)
                    : 0;
                return (
                  <div
                    key={ev.id}
                    onClick={() => setSelectedEv(ev)}
                    className="cursor-pointer grid grid-cols-12 items-center gap-2 py-1 hover:bg-slate-800/40 rounded px-1"
                  >
                    <div className="col-span-4 truncate">
                      <span className="font-mono text-cyan-400 mr-1">{ev.code}</span>
                      <span className="text-slate-200">{ev.name}</span>
                    </div>
                    <div className="col-span-8 h-5 bg-slate-950 rounded relative overflow-hidden border border-slate-800">
                      {ev.start_slot != null ? (
                        <div
                          style={{ left: `${leftPct}%`, width: `${widthPct}%` }}
                          className={`absolute top-0.5 bottom-0.5 rounded ${
                            ev.status === "Completed"
                              ? "bg-emerald-500"
                              : ev.relocated_from_baseline
                              ? "bg-violet-500"
                              : "bg-blue-500"
                          }`}
                          title={`${ev.time_label} @ ${ev.venue_name}`}
                        />
                      ) : (
                        <span className="text-[10px] text-red-400 px-2">{ev.status}</span>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          )}

          {viewMode === "calendar" && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-3 max-h-[580px] overflow-y-auto">
              {[1, 2, 3].map((dayNum) => (
                <div key={dayNum} className="p-3 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2 text-xs">
                  <div className="font-bold text-cyan-300 border-b border-slate-800 pb-1.5">
                    Festival Day {dayNum}
                  </div>
                  {filtered
                    .filter((e) => e.day === dayNum)
                    .map((ev) => (
                      <div
                        key={ev.id}
                        onClick={() => setSelectedEv(ev)}
                        className="cursor-pointer p-2 rounded-lg bg-slate-950 border border-slate-800 hover:border-blue-500"
                      >
                        <div className="font-mono text-[10px] text-cyan-400">{ev.time_label}</div>
                        <div className="font-semibold text-white">{ev.name}</div>
                        <div className="text-[10px] text-slate-400">{ev.venue_name}</div>
                      </div>
                    ))}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Event Full 20-Attribute Inspector */}
        <div className="lg:col-span-4 p-4 rounded-2xl bg-slate-900/85 border border-slate-800 h-[580px] overflow-y-auto text-xs">
          {selectedEv ? (
            <div className="space-y-3">
              <div className="border-b border-slate-800 pb-3">
                <div className="font-mono text-cyan-400">
                  {selectedEv.code} • {selectedEv.category} • Priority {selectedEv.priority}/5
                </div>
                <h2 className="text-base font-bold text-white mt-0.5">{selectedEv.name}</h2>
                <p className="text-slate-400 mt-1">{selectedEv.description}</p>
              </div>

              {selectedEv.immutable_completed && (
                <div className="p-2.5 rounded-xl bg-emerald-950/50 border border-emerald-500/40 text-emerald-200 flex items-center gap-2">
                  <Lock className="w-4 h-4 shrink-0" />
                  Completed Event — Locked &amp; Immutable during all crisis recoveries (HC-12).
                </div>
              )}

              <div className="space-y-1.5 text-slate-300">
                <div className="flex justify-between"><span>Status:</span><strong>{selectedEv.status}</strong></div>
                <div className="flex justify-between"><span>Assigned Venue:</span><strong>{selectedEv.venue_name}</strong></div>
                <div className="flex justify-between"><span>Scheduled Window:</span><strong>{selectedEv.time_label}</strong></div>
                <div className="flex justify-between"><span>Duration + Buffers:</span><strong>{selectedEv.duration_minutes}m (+{selectedEv.setup_minutes}m/{selectedEv.teardown_minutes}m)</strong></div>
                <div className="flex justify-between"><span>Expected / Checked-In:</span><strong>{selectedEv.expected_attendees} / {selectedEv.checked_in_count}</strong></div>
                <div className="flex justify-between"><span>Required Volunteers:</span><strong>{selectedEv.required_volunteers} ({selectedEv.assigned_volunteer_ids?.length || 0} assigned)</strong></div>
                <div className="flex justify-between"><span>Budget Allocation:</span><strong>₹{selectedEv.budget_allocation?.toLocaleString("en-IN")}</strong></div>
                <div className="flex justify-between"><span>Organizer:</span><strong>{selectedEv.organizer_name}</strong></div>
                <div className="flex justify-between"><span>Speaker:</span><strong>{selectedEv.speaker_name || "Panel / N/A"} {!selectedEv.speaker_available ? "(CANCELLED)" : ""}</strong></div>
                <div className="flex justify-between"><span>Sponsor:</span><strong>{selectedEv.sponsor_name || "Institutional"}</strong></div>
              </div>

              <div>
                <div className="font-semibold text-slate-300 mb-1">Required Volunteer Skills (HC-06)</div>
                <div className="flex flex-wrap gap-1.5">
                  {(selectedEv.required_skills || []).map((s: string) => (
                    <span key={s} className="px-2 py-0.5 rounded bg-blue-500/15 border border-blue-500/30 text-cyan-300">
                      {s}
                    </span>
                  ))}
                </div>
              </div>

              <div>
                <div className="font-semibold text-slate-300 mb-1">Accessibility Mandates (HC-11)</div>
                <div className="flex flex-wrap gap-1.5">
                  {(selectedEv.accessibility_requirements || []).map((a: string) => (
                    <span key={a} className="px-2 py-0.5 rounded bg-teal-500/15 border border-teal-500/30 text-teal-300">
                      {a.replace(/_/g, " ")}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          ) : null}
        </div>
      </div>
    </div>
  );
}