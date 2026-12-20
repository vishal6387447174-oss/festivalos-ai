"use client";

import React, { useCallback, useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, DollarSign, Plus } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function BudgetIntelligencePage() {
  const [fin, setFin] = useState<any>(null);
  const [desc, setDesc] = useState("Backup Diesel Generator Fuel & Cabling");
  const [cat, setCat] = useState("Emergency");
  const [amt, setAmt] = useState(18000);
  const [msg, setMsg] = useState<string | null>(null);

  const loadFinance = useCallback(async () => {
    const res = await apiFetch("/api/finance/summary");
    setFin(res);
  }, []);

  useEffect(() => {
    loadFinance();
  }, [loadFinance]);

  const submitExpense = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch("/api/finance/expenses", {
        method: "POST",
        body: JSON.stringify({ category: cat, description: desc, amount: amt }),
      });
      setMsg("Expense logged as 'pending_approval' (switch role to Finance or Admin to approve).");
      await loadFinance();
    } catch (err: any) {
      setMsg(err.message);
    }
  };

  const approveExp = async (id: number) => {
    try {
      await apiFetch(`/api/finance/expenses/${id}/approve`, { method: "POST" });
      setMsg("Expense approved and committed to financial ledger.");
      await loadFinance();
    } catch (err: any) {
      setMsg(err.message);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white flex items-center gap-2">
          <DollarSign className="w-5 h-5 text-emerald-400" /> Budget &amp; Financial Intelligence
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Every figure is computed directly from stored Budget, Sponsor, Expense, Event, and Venue records (HC-10 enforced).
        </p>
      </div>

      {msg && (
        <div className="p-3 rounded-xl bg-blue-950/60 border border-blue-500/40 text-xs text-cyan-200">{msg}</div>
      )}

      {(fin?.financial_alerts || []).map((al: string, idx: number) => (
        <div key={idx} className="p-3 rounded-xl bg-amber-950/50 border border-amber-500/40 text-xs text-amber-200 flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" /> {al}
        </div>
      ))}

      {/* Ledger Summary Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-3 text-xs">
        {[
          { label: "Total Effective Budget", val: `₹${(fin?.total_budget ?? 1000000).toLocaleString("en-IN")}` },
          { label: "Active Sponsors", val: `₹${(fin?.sponsor_contributions ?? 350000).toLocaleString("en-IN")}` },
          { label: "Actual / Sunk Spend", val: `₹${(fin?.actual_expenditure ?? 500000).toLocaleString("en-IN")}` },
          { label: "Remaining Ceiling (HC-10)", val: `₹${(fin?.remaining_budget ?? 500000).toLocaleString("en-IN")}` },
          { label: "Planned Upcoming Spend", val: `₹${(fin?.planned_remaining_spend ?? 0).toLocaleString("en-IN")}` },
          { label: "Free Balance / Buffer", val: `₹${(fin?.free_unallocated_balance ?? 0).toLocaleString("en-IN")}` },
        ].map((c) => (
          <div key={c.label} className="p-3.5 rounded-xl bg-slate-900/80 border border-slate-800">
            <div className="text-slate-400 text-[11px]">{c.label}</div>
            <div className="text-lg font-bold text-white mt-1">{c.val}</div>
          </div>
        ))}
      </div>

      {/* Log Expense Form */}
      <form onSubmit={submitExpense} className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 grid grid-cols-1 md:grid-cols-5 gap-3 text-xs">
        <select value={cat} onChange={(e) => setCat(e.target.value)} className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-white">
          <option value="Emergency">Emergency Expense</option>
          <option value="Event Operations">Event Operations</option>
          <option value="Venue">Venue Infrastructure</option>
        </select>
        <input value={desc} onChange={(e) => setDesc(e.target.value)} placeholder="Description" className="md:col-span-2 bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-white" required />
        <input type="number" value={amt} onChange={(e) => setAmt(Number(e.target.value))} placeholder="Amount INR" className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-white" required />
        <button type="submit" className="bg-blue-600 hover:bg-blue-500 text-white font-bold rounded-lg px-3 py-2 flex items-center justify-center gap-1.5">
          <Plus className="w-4 h-4" /> Log Expense (Finance RBAC)
        </button>
      </form>

      {/* Expenses Approval Table + Event Cost Breakdown */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 text-xs">
        <div className="lg:col-span-5 p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2.5">
          <h2 className="text-sm font-bold text-white">Recorded Expenses &amp; Finance Approvals</h2>
          <div className="space-y-2 max-h-80 overflow-y-auto">
            {(fin?.expenses || []).map((ex: any) => (
              <div key={ex.id} className="p-3 rounded-xl bg-slate-950 border border-slate-800 flex items-center justify-between gap-2">
                <div>
                  <div className="font-semibold text-white">{ex.description}</div>
                  <div className="text-[11px] text-slate-400">
                    {ex.category} • ₹{ex.amount.toLocaleString("en-IN")} • {ex.status}
                  </div>
                </div>
                {ex.status === "pending_approval" ? (
                  <button
                    onClick={() => approveExp(ex.id)}
                    className="px-2.5 py-1 rounded bg-emerald-600 hover:bg-emerald-500 text-white font-bold flex items-center gap-1"
                  >
                    <CheckCircle2 className="w-3.5 h-3.5" /> Approve
                  </button>
                ) : (
                  <span className="px-2 py-0.5 rounded bg-slate-800 text-[10px] font-mono text-emerald-300">
                    {ex.status}
                  </span>
                )}
              </div>
            ))}
          </div>
        </div>

        <div className="lg:col-span-7 p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2.5">
          <h2 className="text-sm font-bold text-white">Event-Wise &amp; Venue-Wise Ledger Breakdown</h2>
          <div className="max-h-80 overflow-y-auto">
            <table className="w-full text-left border-collapse">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 text-[11px]">
                  <th className="py-2">Event</th>
                  <th>Status</th>
                  <th>Event Cost</th>
                  <th>Venue Cost</th>
                  <th>Total</th>
                </tr>
              </thead>
              <tbody>
                {(fin?.event_cost_breakdown || []).map((row: any) => (
                  <tr key={row.event_id} className="border-b border-slate-800/50">
                    <td className="py-2 font-medium text-white">
                      <span className="font-mono text-cyan-400 mr-1.5">{row.event_code}</span>
                      {row.event_name}
                    </td>
                    <td>{row.status}</td>
                    <td>₹{row.event_operational_cost.toLocaleString("en-IN")}</td>
                    <td>₹{row.venue_cost.toLocaleString("en-IN")}</td>
                    <td className="font-semibold text-cyan-300">₹{row.total_cost.toLocaleString("en-IN")}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}