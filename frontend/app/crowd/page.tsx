"use client";

import React, { useEffect, useState } from "react";
import { Activity, AlertTriangle } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function CrowdIntelligencePage() {
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    apiFetch("/api/crowd/intelligence").then(setData).catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white flex items-center gap-2">
          <Activity className="w-5 h-5 text-cyan-400" /> Crowd Intelligence &amp; Congestion Redistribution
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">{data?.data_source_disclosure}</p>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-xs">
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">Expected Cohort</div>
          <div className="text-xl font-bold text-white mt-1">{(data?.expected_festival_attendance ?? 5000).toLocaleString("en-IN")}</div>
        </div>
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">Cumulative Event Check-ins</div>
          <div className="text-xl font-bold text-cyan-300 mt-1">{(data?.event_cumulative_checkins ?? 0).toLocaleString("en-IN")}</div>
        </div>
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">QR Demo Tokens Checked In</div>
          <div className="text-xl font-bold text-emerald-400 mt-1">
            {data?.qr_demo_checked_in ?? 0} / {data?.qr_demo_registrations ?? 0}
          </div>
        </div>
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">Estimated No-Show Rate</div>
          <div className="text-xl font-bold text-amber-300 mt-1">{data?.no_show_rate_pct ?? 0}%</div>
        </div>
      </div>

      {(data?.congestion_alerts || []).map((c: any) => (
        <div key={c.venue_code} className="p-3.5 rounded-xl bg-amber-950/50 border border-amber-500/40 text-xs text-amber-200 flex items-center gap-2.5">
          <AlertTriangle className="w-5 h-5 shrink-0 text-amber-400" />
          <div>
            <strong>{c.venue_code} — {c.venue_name} ({c.occupancy_pct}% Occupied):</strong> {c.recommendation}
          </div>
        </div>
      ))}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-3 text-xs">
        {(data?.venue_occupancy || []).map((v: any) => (
          <div key={v.id} className="p-3.5 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2">
            <div className="flex justify-between">
              <span className="font-mono text-cyan-400 font-bold">{v.code}</span>
              <span className="text-[10px] uppercase">{v.status}</span>
            </div>
            <div className="font-semibold text-white truncate">{v.name}</div>
            <div className="text-lg font-extrabold text-white">{v.utilization_pct}%</div>
            <div className="text-[11px] text-slate-400">{v.live_occupancy} / {v.capacity} pax</div>
          </div>
        ))}
      </div>
    </div>
  );
}