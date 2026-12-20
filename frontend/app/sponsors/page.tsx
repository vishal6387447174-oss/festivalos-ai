"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { HeartHandshake } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function SponsorManagementPage() {
  const [sponsors, setSponsors] = useState<any[]>([]);

  useEffect(() => {
    apiFetch("/api/sponsors").then(setSponsors).catch(() => {});
  }, []);

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <HeartHandshake className="w-5 h-5 text-violet-400" /> Sponsor Intelligence &amp; Dependency Risk
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Contributions, deliverables, event associations, restrictions, and automatic withdrawal financial impact modeling.
          </p>
        </div>
        <Link href="/crisis" className="px-3.5 py-2 rounded-xl bg-slate-900 border border-slate-700 text-xs text-cyan-300 hover:bg-slate-800">
          Simulate/Trigger Sponsor Withdrawal in Crisis Room →
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 text-xs">
        {sponsors.map((s) => (
          <div key={s.id} className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2.5">
            <div className="flex justify-between items-center">
              <span className="font-mono text-cyan-400 font-bold">{s.code} • {s.tier} Tier</span>
              <span
                className={`px-2 py-0.5 rounded font-bold uppercase text-[10px] ${
                  s.status === "active" ? "bg-emerald-500/20 text-emerald-300" : "bg-red-500/20 text-red-300"
                }`}
              >
                {s.status}
              </span>
            </div>
            <h3 className="text-base font-bold text-white">{s.name}</h3>
            <div className="text-lg font-extrabold text-emerald-300">₹{s.contribution_amount.toLocaleString("en-IN")}</div>
            <div className="text-[11px] text-slate-400">
              If withdrawn, remaining festival ceiling drops to:{" "}
              <strong className="text-amber-300">₹{s.withdrawal_budget_after_inr.toLocaleString("en-IN")}</strong>
            </div>
            <div>
              <div className="text-slate-300 font-semibold mb-1">Contracted Deliverables:</div>
              <div className="flex flex-wrap gap-1">
                {(s.deliverables || []).map((d: string) => (
                  <span key={d} className="px-2 py-0.5 rounded bg-slate-800 text-slate-200 text-[10px]">{d}</span>
                ))}
              </div>
            </div>
            <div className="text-[11px] text-slate-400 pt-1 border-t border-slate-800">
              Associated Events: <strong className="text-cyan-300">{(s.associated_event_codes || []).join(", ")}</strong>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}