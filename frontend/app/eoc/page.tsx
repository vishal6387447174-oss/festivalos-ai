"use client";

import React, { useCallback, useEffect, useState } from "react";
import { ArrowUpCircle, PhoneCall, ShieldAlert } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function EOCPage() {
  const [data, setData] = useState<any>(null);

  const loadEOC = useCallback(async () => {
    const res = await apiFetch("/api/eoc/overview");
    setData(res);
  }, []);

  useEffect(() => {
    loadEOC();
  }, [loadEOC]);

  const escalate = async (id: number) => {
    await apiFetch(`/api/eoc/incidents/${id}/escalate`, { method: "POST" });
    await loadEOC();
  };

  return (
    <div className="space-y-6">
      <div className="p-4 rounded-2xl bg-red-950/45 border border-red-500/40 text-xs text-red-100">
        <div className="font-bold text-sm flex items-center gap-2 text-white">
          <ShieldAlert className="w-5 h-5 text-red-400" /> Emergency Operations Center (EOC)
        </div>
        <p className="mt-1">{data?.responder_disclaimer}</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3 text-xs">
        {(data?.emergency_contacts || []).map((c: any) => (
          <div key={c.unit} className="p-3.5 rounded-xl bg-slate-900/80 border border-slate-800 space-y-1">
            <div className="font-bold text-white flex items-center gap-1.5">
              <PhoneCall className="w-3.5 h-3.5 text-emerald-400" /> {c.unit}
            </div>
            <div className="font-mono text-cyan-300">{c.ext}</div>
            <div className="text-slate-400">{c.location}</div>
          </div>
        ))}
      </div>

      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-3 text-xs">
        <h2 className="text-sm font-bold text-white">Active &amp; Historical Emergency Incident Checklists</h2>
        <div className="space-y-3">
          {(data?.incidents || []).map((inc: any) => (
            <div key={inc.id} className="p-4 rounded-xl bg-slate-950 border border-slate-800 space-y-2">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <span className="font-mono text-red-400 font-bold mr-2">{inc.code}</span>
                  <strong className="text-white text-sm">{inc.title}</strong>
                  <span className="ml-2 text-slate-400">• {inc.location_zone} • Tier {inc.escalation_level}</span>
                </div>
                <button
                  onClick={() => escalate(inc.id)}
                  className="px-3 py-1 rounded-lg bg-red-600/30 hover:bg-red-600/50 border border-red-500/40 text-red-200 font-semibold flex items-center gap-1"
                >
                  <ArrowUpCircle className="w-3.5 h-3.5" /> Escalate Tier
                </button>
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-1.5 pt-1">
                {(inc.checklist || []).map((chk: any) => (
                  <div key={chk.step} className="text-[11px] text-slate-300">
                    {chk.done ? "☑" : "☐"} Step {chk.step}: {chk.label}
                  </div>
                ))}
              </div>
            </div>
          ))}
          {(!data?.incidents || data.incidents.length === 0) && (
            <div className="text-slate-500 p-4 text-center">No emergency incidents currently open.</div>
          )}
        </div>
      </div>
    </div>
  );
}