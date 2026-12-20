"use client";

import React, { useEffect, useState } from "react";
import { AlertTriangle, CalendarPlus, Loader2, Plus, X } from "lucide-react";
import { formatINR } from "@/services/api";

const ALL_SKILLS = [
  "Audio/AV",
  "Stage Management",
  "Crowd Control",
  "Tech Support",
  "Medical/First Aid",
  "Accessibility Support",
  "Hospitality",
  "Security",
];

const SLOT_OPTIONS = [
  { label: "Day 1 · 15:00 (Slot 14)", value: 14 },
  { label: "Day 1 · 17:00 (Slot 18)", value: 18 },
  { label: "Day 1 · 19:00 (Slot 22)", value: 22 },
  { label: "Day 2 · 09:00 (Slot 30)", value: 30 },
  { label: "Day 2 · 11:00 (Slot 34)", value: 34 },
  { label: "Day 2 · 13:00 (Slot 38)", value: 38 },
  { label: "Day 2 · 16:00 (Slot 44)", value: 44 },
  { label: "Day 3 · 09:00 (Slot 58)", value: 58 },
  { label: "Day 3 · 11:30 (Slot 63)", value: 63 },
  { label: "Day 3 · 14:00 (Slot 68)", value: 68 },
  { label: "Day 3 · 17:00 (Slot 74)", value: 74 },
];

interface AddEventModalProps {
  open: boolean;
  busy: boolean;
  venues: any[];
  existingCodes: string[];
  remainingFunds: number;
  onClose: () => void;
  onAddEvent: (payload: Record<string, any>) => Promise<void>;
}

function suggestNextCode(existing: string[]): string {
  let maxNum = 30;
  for (const c of existing) {
    const m = /^EVT-(\d+)$/i.exec(c);
    if (m) maxNum = Math.max(maxNum, Number(m[1]));
  }
  return `EVT-${String(maxNum + 1).padStart(3, "0")}`;
}

export default function AddEventModal({
  open,
  busy,
  venues,
  existingCodes,
  remainingFunds,
  onClose,
  onAddEvent,
}: AddEventModalProps) {
  const [code, setCode] = useState("EVT-031");
  const [name, setName] = useState("");
  const [category, setCategory] = useState("Workshop");
  const [priority, setPriority] = useState(4);
  const [attendees, setAttendees] = useState(180);
  const [duration, setDuration] = useState(90);
  const [cost, setCost] = useState(7500);
  const [volunteers, setVolunteers] = useState(2);
  const [skills, setSkills] = useState<string[]>(["Tech Support"]);
  const [preferredVenueId, setPreferredVenueId] = useState<string>("");
  const [preferredSlot, setPreferredSlot] = useState<number>(34);
  const [speakerName, setSpeakerName] = useState("");
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    if (open) {
      setCode(suggestNextCode(existingCodes));
      setErr(null);
    }
  }, [open, existingCodes]);

  if (!open) return null;

  const openVenues = (venues || []).filter((v) => v.status === "open");
  const selectedVenue = openVenues.find((v) => String(v.id) === preferredVenueId);
  const estimatedTotal = Number(cost) + (selectedVenue ? Number(selectedVenue.operating_cost_inr || 0) : 2000);
  const overBudget = estimatedTotal > remainingFunds;

  const toggleSkill = (sk: string) => {
    setSkills((prev) =>
      prev.includes(sk) ? (prev.length > 1 ? prev.filter((x) => x !== sk) : prev) : [...prev, sk]
    );
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr(null);
    if (!code.trim() || !name.trim()) {
      setErr("Please enter both Event ID and Event Title.");
      return;
    }
    try {
      await onAddEvent({
        code: code.trim().toUpperCase(),
        name: name.trim(),
        category,
        priority: Number(priority),
        expected_attendees: Number(attendees),
        duration_minutes: Number(duration),
        budget_allocation: Number(cost),
        required_volunteers: Number(volunteers),
        required_skills: skills,
        preferred_venue_id: preferredVenueId ? Number(preferredVenueId) : null,
        preferred_start_slot: Number(preferredSlot),
        speaker_name: speakerName.trim() || null,
      });
      setName("");
      setSpeakerName("");
      onClose();
    } catch (e: any) {
      setErr(e.message || "Unable to add event.");
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-slate-950/60 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-white border border-slate-200 rounded-3xl shadow-2xl w-full max-w-2xl max-h-[92vh] flex flex-col overflow-hidden">
        {/* Header */}
        <div className="px-6 py-4 bg-gradient-to-r from-indigo-950 to-indigo-800 text-white flex items-center justify-between">
          <div>
            <div className="text-[11px] font-mono font-bold uppercase tracking-wider text-emerald-300 flex items-center gap-1.5">
              <CalendarPlus className="w-3.5 h-3.5" /> LIVE OR-TOOLS CP-SAT EVENT SCHEDULER
            </div>
            <h2 className="text-base sm:text-lg font-extrabold mt-0.5">
              Add New Festival Event &amp; Re-Optimize Timetable
            </h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="p-1.5 rounded-xl bg-white/10 hover:bg-white/20 text-white"
            aria-label="Close Add Event modal"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-5 sm:p-6 space-y-4 overflow-y-auto flex-1 text-xs">
          {/* Row 1: ID + Title */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <label className="block font-bold text-slate-700 mb-1">Event ID *</label>
              <input
                value={code}
                onChange={(e) => setCode(e.target.value)}
                placeholder="EVT-031"
                className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 font-mono font-bold focus:outline-none focus:border-indigo-500"
                required
              />
            </div>
            <div className="sm:col-span-2">
              <label className="block font-bold text-slate-700 mb-1">Event Title *</label>
              <input
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="e.g., Generative AI Hackathon Sprint"
                className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 focus:outline-none focus:border-indigo-500"
                required
              />
            </div>
          </div>

          {/* Row 2: Category, Priority, Attendees, Duration */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div>
              <label className="block font-bold text-slate-700 mb-1">Category</label>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900"
              >
                {["Workshop", "Tech", "Keynote", "Robotics", "Cultural", "Flagship"].map((c) => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block font-bold text-slate-700 mb-1">Priority</label>
              <select
                value={priority}
                onChange={(e) => setPriority(Number(e.target.value))}
                className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 font-semibold"
              >
                <option value={5}>P5 · Critical</option>
                <option value={4}>P4 · High</option>
                <option value={3}>P3 · Medium</option>
                <option value={2}>P2 · Standard</option>
                <option value={1}>P1 · Low</option>
              </select>
            </div>
            <div>
              <label className="block font-bold text-slate-700 mb-1">Attendees *</label>
              <input
                type="number"
                min={10}
                max={1800}
                value={attendees}
                onChange={(e) => setAttendees(Number(e.target.value))}
                className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 tabular-nums font-mono"
                required
              />
            </div>
            <div>
              <label className="block font-bold text-slate-700 mb-1">Duration</label>
              <select
                value={duration}
                onChange={(e) => setDuration(Number(e.target.value))}
                className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 font-mono"
              >
                <option value={60}>60 min</option>
                <option value={90}>90 min</option>
                <option value={120}>120 min</option>
                <option value={180}>180 min</option>
              </select>
            </div>
          </div>

          {/* Row 3: Operating Cost, Min Volunteers, Speaker */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
            <div>
              <label className="block font-bold text-slate-700 mb-1">Event Cost (₹) *</label>
              <input
                type="number"
                min={0}
                max={200000}
                step={500}
                value={cost}
                onChange={(e) => setCost(Number(e.target.value))}
                className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 tabular-nums font-mono"
                required
              />
            </div>
            <div>
              <label className="block font-bold text-slate-700 mb-1">Min Volunteers *</label>
              <input
                type="number"
                min={1}
                max={10}
                value={volunteers}
                onChange={(e) => setVolunteers(Number(e.target.value))}
                className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 tabular-nums font-mono"
                required
              />
            </div>
            <div>
              <label className="block font-bold text-slate-700 mb-1">Speaker (Optional)</label>
              <input
                value={speakerName}
                onChange={(e) => setSpeakerName(e.target.value)}
                placeholder="e.g., Dr. Ananya Verma"
                className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900"
              />
            </div>
          </div>

          {/* Row 4: Preferred Room & Preferred Slot */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block font-bold text-slate-700 mb-1">Preferred Venue (Open Rooms)</label>
              <select
                value={preferredVenueId}
                onChange={(e) => setPreferredVenueId(e.target.value)}
                className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900"
              >
                <option value="">Auto-Select Best Fit Room (CP-SAT)</option>
                {openVenues.map((v) => (
                  <option key={v.id} value={v.id}>
                    {v.code} · {v.name} ({v.capacity} seats · {formatINR(v.operating_cost_inr)})
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block font-bold text-slate-700 mb-1">Preferred Time Slot</label>
              <select
                value={preferredSlot}
                onChange={(e) => setPreferredSlot(Number(e.target.value))}
                className="w-full bg-slate-50 border border-slate-300 rounded-xl px-3 py-2 text-slate-900 font-mono"
              >
                {SLOT_OPTIONS.map((opt) => (
                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                ))}
              </select>
            </div>
          </div>

          {/* Row 5: Required Volunteer Skills */}
          <div>
            <label className="block font-bold text-slate-700 mb-1.5">
              Required Volunteer Skills ({skills.length} selected)
            </label>
            <div className="flex flex-wrap gap-1.5">
              {ALL_SKILLS.map((sk) => {
                const active = skills.includes(sk);
                return (
                  <button
                    key={sk}
                    type="button"
                    onClick={() => toggleSkill(sk)}
                    className={`px-2.5 py-1 rounded-lg border font-bold text-[11px] transition-colors ${
                      active
                        ? "bg-indigo-600 text-white border-indigo-600 shadow-sm"
                        : "bg-slate-50 text-slate-600 border-slate-300 hover:border-indigo-400"
                    }`}
                  >
                    {sk}
                  </button>
                );
              })}
            </div>
          </div>

          {/* Budget Headroom Preview */}
          <div
            className={`p-3 rounded-2xl border flex items-center justify-between tabular-nums ${
              overBudget
                ? "bg-amber-50 border-amber-300 text-amber-900"
                : "bg-emerald-50 border-emerald-300 text-emerald-900"
            }`}
          >
            <div className="flex items-center gap-2">
              {overBudget && <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0" />}
              <span className="font-semibold">
                {overBudget
                  ? "Est. cost exceeds remaining funds — CP-SAT may reprioritize lower-priority events to fit budget."
                  : "Fits cleanly within available remaining funds."}
              </span>
            </div>
            <span className="font-mono font-extrabold shrink-0 ml-2">
              Free: {formatINR(remainingFunds)}
            </span>
          </div>

          {err && (
            <div className="p-3 rounded-xl bg-rose-50 border border-rose-300 text-rose-800 font-semibold">
              {err}
            </div>
          )}

          {/* Footer */}
          <div className="pt-3 border-t border-slate-200 flex items-center justify-end gap-2.5">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 rounded-xl bg-white hover:bg-slate-100 border border-slate-300 text-slate-700 font-bold"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={busy}
              className="px-5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white font-extrabold flex items-center gap-1.5 shadow-md"
            >
              {busy ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <Plus className="w-3.5 h-3.5" />}
              {busy ? "Scheduling via CP-SAT..." : "Add Event & Run CP-SAT"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
