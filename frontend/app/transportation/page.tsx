"use client";

import React, { useEffect, useState } from "react";
import { Bus } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function TransportationPage() {
  const [routes, setRoutes] = useState<any[]>([]);

  useEffect(() => {
    apiFetch("/api/transport").then(setRoutes).catch(() => {});
  }, []);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-xl font-bold text-white flex items-center gap-2">
          <Bus className="w-5 h-5 text-blue-400" /> Transportation, Shuttle &amp; Parking Intelligence
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">
          EV Shuttle loops, parking bay utilization, step-free mobility corridors, and 3D Digital Twin route polylines.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 text-xs">
        {routes.map((r) => (
          <div key={r.id} className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2.5">
            <div className="flex items-center justify-between">
              <span className="font-mono text-cyan-400 font-bold">{r.route_code} • {r.route_type}</span>
              <span
                className={`px-2 py-0.5 rounded font-bold uppercase text-[10px] ${
                  r.status === "active" ? "bg-emerald-500/20 text-emerald-300" : "bg-red-500/20 text-red-300"
                }`}
              >
                {r.status}
              </span>
            </div>
            <h3 className="text-sm font-bold text-white">{r.name}</h3>
            <div className="flex justify-between text-slate-300">
              <span>Load: <strong>{r.current_load} / {r.capacity}</strong> ({r.load_pct}%)</span>
              <span>Congestion: <strong className="uppercase">{r.congestion_level}</strong></span>
            </div>
            <div className="text-[11px] text-slate-400">
              <div>Pickups: {(r.pickup_points || []).join(" → ")}</div>
              <div>Drop-offs: {(r.dropoff_points || []).join(" → ")}</div>
            </div>
            {r.wheelchair_accessible && (
              <div className="text-[10px] text-teal-300 font-semibold">✓ Wheelchair-Accessible Low-Floor Corridor</div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}