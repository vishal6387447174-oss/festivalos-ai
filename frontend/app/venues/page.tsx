"use client";

import React, { useEffect, useState } from "react";
import { MapPin } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function VenueManagementPage() {
  const [venues, setVenues] = useState<any[]>([]);

  useEffect(() => {
    apiFetch("/api/venues").then(setVenues).catch(() => {});
  }, []);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-xl font-bold text-white flex items-center gap-2">
          <MapPin className="w-5 h-5 text-indigo-400" /> Venue Intelligence &amp; Suitability Matrix ({venues.length} Venues)
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Capacity headroom (HC-01), non-overlapping slot integrity (HC-02), accessibility infrastructure (HC-11), suitability scoring, and fallback alternatives.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
        {venues.map((v) => (
          <div key={v.id} className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-3">
            <div className="flex items-start justify-between">
              <div>
                <div className="font-mono text-cyan-400">
                  {v.code} • {v.zone} • {v.venue_type}
                </div>
                <h2 className="text-base font-bold text-white mt-0.5">{v.name}</h2>
              </div>
              <div className="text-right">
                <span
                  className={`px-2 py-0.5 rounded font-bold uppercase text-[10px] ${
                    v.status === "open"
                      ? "bg-emerald-500/20 text-emerald-300"
                      : "bg-red-500/20 text-red-300"
                  }`}
                >
                  {v.status}
                </span>
                <div className="text-[11px] text-violet-300 font-semibold mt-1">
                  Suitability: {v.suitability_score}/100
                </div>
              </div>
            </div>

            <div>
              <div className="flex justify-between text-[11px] text-slate-300 mb-1">
                <span>Live Occupancy: {v.live_occupancy} / {v.capacity}</span>
                <span>{v.occupancy_pct}% • Cost ₹{v.base_cost.toLocaleString("en-IN")}/event</span>
              </div>
              <div className="h-2 rounded-full bg-slate-950 overflow-hidden">
                <div
                  className={`h-full ${
                    v.status !== "open" ? "bg-red-500" : v.occupancy_pct >= 85 ? "bg-amber-500" : "bg-cyan-500"
                  }`}
                  style={{ width: `${Math.min(100, v.occupancy_pct)}%` }}
                />
              </div>
            </div>

            <div className="flex flex-wrap gap-1.5">
              {(v.accessibility_features || []).map((f: string) => (
                <span key={f} className="px-2 py-0.5 rounded bg-teal-500/10 border border-teal-500/30 text-teal-300 text-[10px]">
                  {f.replace(/_/g, " ")}
                </span>
              ))}
            </div>

            <div className="text-[11px] text-slate-400 flex justify-between pt-1 border-t border-slate-800">
              <span>Assigned Events: <strong className="text-white">{v.assigned_event_count}</strong></span>
              <span>
                Alternative Fallbacks:{" "}
                <strong className="text-cyan-300">
                  {(v.alternative_venues || []).map((a: any) => a.code).join(", ") || "Primary Max Hall"}
                </strong>
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}