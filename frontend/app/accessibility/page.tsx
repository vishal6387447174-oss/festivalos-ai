"use client";

import React, { useEffect, useState } from "react";
import { Accessibility, CheckCircle2 } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function AccessibilityPage() {
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    apiFetch("/api/accessibility").then(setData).catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white flex items-center gap-2">
          <Accessibility className="w-5 h-5 text-teal-400" /> Accessibility Intelligence (Hard Constraint HC-11)
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Step-free wheelchair corridors, 1:12 gradient ramps, accessible seating, hearing loops, and OR-Tools CP-SAT constraint enforcement.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
        {(data?.infrastructure_audits || []).map((a: any) => (
          <div key={a.id} className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2">
            <div className="flex justify-between">
              <span className="font-mono text-teal-300 font-bold">{a.code}</span>
              <span className="text-emerald-400 flex items-center gap-1 font-semibold">
                <CheckCircle2 className="w-3.5 h-3.5" /> {a.compliance_status}
              </span>
            </div>
            <h3 className="text-sm font-bold text-white">{a.title}</h3>
            <div className="flex flex-wrap gap-1.5">
              {(a.features || []).map((f: string) => (
                <span key={f} className="px-2 py-0.5 rounded bg-teal-500/15 text-teal-200 text-[10px]">
                  {f.replace(/_/g, " ")}
                </span>
              ))}
            </div>
            <div className="text-[11px] text-slate-400">
              {a.notes} • Dedicated Assistance Staff: <strong>{a.assistance_volunteers_required}</strong>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}