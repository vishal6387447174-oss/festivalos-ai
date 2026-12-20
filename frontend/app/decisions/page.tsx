"use client";

import React, { useEffect, useState } from "react";
import { History } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function DecisionHistoryPage() {
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    apiFetch("/api/decisions/history").then(setData).catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white flex items-center gap-2">
          <History className="w-5 h-5 text-violet-400" /> Decision Memory &amp; Approval Lineage
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Contextual decision archive across human approvals, rejected alternatives, Chief AI syntheses, and CP-SAT solver outcomes. Historical records inform context without overriding fresh constraint validation.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 text-xs">
        <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2.5">
          <h2 className="text-sm font-bold text-white">Human Approval &amp; Rejection Decisions</h2>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {(data?.approvals || []).map((a: any) => (
              <div key={a.id} className="p-3 rounded-xl bg-slate-950 border border-slate-800 space-y-1">
                <div className="flex justify-between">
                  <span className="font-mono text-cyan-400">{a.approval_code}</span>
                  <span
                    className={`px-2 py-0.5 rounded uppercase font-bold text-[10px] ${
                      a.status === "approved"
                        ? "bg-emerald-500/20 text-emerald-300"
                        : a.status === "rejected"
                        ? "bg-red-500/20 text-red-300"
                        : "bg-amber-500/20 text-amber-300"
                    }`}
                  >
                    {a.status}
                  </span>
                </div>
                <div className="font-semibold text-white">{a.title}</div>
                <div className="text-slate-400">{a.summary}</div>
                {a.decided_by && (
                  <div className="text-[11px] text-slate-400">
                    Decided by <strong>{a.decided_by}</strong> ({a.decided_role}) • {a.decision_notes}
                  </div>
                )}
              </div>
            ))}
            {(!data?.approvals || data.approvals.length === 0) && (
              <div className="text-slate-500 p-4">No approval decisions recorded yet.</div>
            )}
          </div>
        </div>

        <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2.5">
          <h2 className="text-sm font-bold text-white">Historical Recovery Plans &amp; Chief AI Syntheses</h2>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {(data?.recovery_plans || []).map((p: any) => (
              <div key={p.id} className="p-3 rounded-xl bg-slate-950 border border-slate-800">
                <div className="flex justify-between">
                  <span className="font-mono text-violet-300">{p.plan_code} • {p.solver_status}</span>
                  <span className="uppercase text-[10px] text-slate-300">{p.status}</span>
                </div>
                <div className="font-semibold text-white mt-0.5">{p.strategy_name}</div>
                <div className="text-slate-400 mt-0.5">
                  Preserved {p.events_preserved} • Moved {p.events_moved_venue} • Spend ₹{p.total_spend.toLocaleString("en-IN")}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}