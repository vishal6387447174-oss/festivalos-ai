"use client";

import React, { useEffect, useState } from "react";
import { ShieldCheck } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function AuditTrailPage() {
  const [logs, setLogs] = useState<any[]>([]);
  const [filter, setFilter] = useState("");

  useEffect(() => {
    apiFetch("/api/audit-logs").then(setLogs).catch(() => {});
  }, []);

  const filtered = logs.filter(
    (l) =>
      l.action.toLowerCase().includes(filter.toLowerCase()) ||
      l.module.toLowerCase().includes(filter.toLowerCase()) ||
      l.actor_username.toLowerCase().includes(filter.toLowerCase()) ||
      l.summary.toLowerCase().includes(filter.toLowerCase())
  );

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <ShieldCheck className="w-5 h-5 text-emerald-400" /> Complete Immutable Audit Trail ({logs.length} Entries)
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Chronological cryptographic-grade record of every login, optimization run, crisis shock, RBAC denial, rollback, and human approval.
          </p>
        </div>
        <input
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          placeholder="Filter by action, module, actor..."
          className="bg-slate-900 border border-slate-700 rounded-xl px-3.5 py-2 text-xs text-white w-64"
        />
      </div>

      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 overflow-x-auto text-xs">
        <table className="w-full text-left border-collapse">
          <thead>
            <tr className="border-b border-slate-800 text-slate-400">
              <th className="py-2">ID</th>
              <th>Timestamp</th>
              <th>Actor (Role)</th>
              <th>Module</th>
              <th>Action</th>
              <th>Status</th>
              <th>Summary</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((l) => (
              <tr key={l.id} className="border-b border-slate-800/50">
                <td className="py-2 font-mono text-slate-400">#{l.id}</td>
                <td className="font-mono text-[11px] text-slate-400">{new Date(l.created_at).toLocaleTimeString()}</td>
                <td className="font-semibold text-white">
                  {l.actor_username} <span className="text-cyan-400 font-mono">({l.actor_role})</span>
                </td>
                <td className="text-slate-300">{l.module}</td>
                <td className="font-mono text-blue-300">{l.action}</td>
                <td>
                  <span
                    className={`px-2 py-0.5 rounded uppercase text-[10px] font-bold ${
                      l.status === "committed"
                        ? "bg-emerald-500/20 text-emerald-300"
                        : "bg-red-500/20 text-red-300"
                    }`}
                  >
                    {l.status}
                  </span>
                </td>
                <td className="text-slate-300 max-w-md">{l.summary}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}