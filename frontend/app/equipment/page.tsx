"use client";

import React, { useCallback, useEffect, useState } from "react";
import { CheckCircle2, Wrench } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function EquipmentManagementPage() {
  const [data, setData] = useState<any>(null);
  const [msg, setMsg] = useState<string | null>(null);

  const loadEquip = useCallback(async () => {
    const res = await apiFetch("/api/resources");
    setData(res);
  }, []);

  useEffect(() => {
    loadEquip();
  }, [loadEquip]);

  const repair = async (id: number) => {
    try {
      await apiFetch(`/api/resources/${id}/repair`, { method: "POST" });
      setMsg("Equipment units repaired and restored to healthy pool.");
      await loadEquip();
    } catch (e: any) {
      setMsg(e.message);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white flex items-center gap-2">
          <Wrench className="w-5 h-5 text-sky-400" /> Equipment Management &amp; Predictive Maintenance
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Cumulative non-double-booking (HC-04) across 9 resource categories + explainable rules-based Predictive Maintenance alerts.
        </p>
      </div>

      {msg && (
        <div className="p-3 rounded-xl bg-emerald-950/60 border border-emerald-500/40 text-xs text-emerald-200">{msg}</div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
        {(data?.inventory || []).map((r: any) => (
          <div key={r.resource_id} className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2.5">
            <div className="flex items-center justify-between">
              <span className="font-mono text-cyan-400 font-bold">{r.code} • {r.category}</span>
              <span
                className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${
                  r.maintenance_status === "healthy"
                    ? "bg-emerald-500/20 text-emerald-300"
                    : "bg-red-500/20 text-red-300"
                }`}
              >
                {r.maintenance_status}
              </span>
            </div>
            <h3 className="text-sm font-bold text-white">{r.name}</h3>
            <div className="grid grid-cols-2 gap-2 text-[11px] text-slate-300">
              <div>Available: <strong>{r.available_quantity} / {r.total_quantity}</strong></div>
              <div>Faulty Units: <strong className={r.faulty_quantity > 0 ? "text-red-400" : ""}>{r.faulty_quantity}</strong></div>
              <div>Condition Score: <strong>{r.condition_score}%</strong></div>
              <div>Reservations: <strong>{r.active_reservation_windows} windows</strong></div>
            </div>
            <div className="text-[11px] text-slate-400">{r.recommended_action}</div>
            {r.faulty_quantity > 0 && (
              <button
                onClick={() => repair(r.resource_id)}
                className="w-full py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-bold flex items-center justify-center gap-1"
              >
                <CheckCircle2 className="w-3.5 h-3.5" /> Repair &amp; Restore Pool
              </button>
            )}
          </div>
        ))}
      </div>

      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2 text-xs">
        <h2 className="text-sm font-bold text-white">Inspection &amp; Fault Maintenance History</h2>
        <div className="space-y-1.5 max-h-60 overflow-y-auto">
          {(data?.maintenance_records || []).map((m: any) => (
            <div key={m.id} className="p-2.5 rounded-xl bg-slate-950 border border-slate-800 flex justify-between">
              <span>
                <strong className="uppercase text-cyan-300 mr-2">{m.record_type}</strong>
                {m.description}
              </span>
              <span className="text-slate-400 font-mono text-[10px]">{m.status}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}