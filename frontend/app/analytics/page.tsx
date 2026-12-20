"use client";

import React, { useEffect, useState } from "react";
import { Download, FileBarChart2, FileText } from "lucide-react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { apiFetch, downloadAuthenticatedFile } from "@/services/api";

export default function AnalyticsReportsPage() {
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    apiFetch("/api/analytics/overview").then(setData).catch(() => {});
  }, []);

  const perf = data?.festival_performance || {};
  const fin = data?.budget_utilization || {};
  const vol = data?.volunteer_efficiency || {};
  const cr = data?.crisis_recovery || {};

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <FileBarChart2 className="w-5 h-5 text-cyan-400" /> Analytics &amp; Executive Reporting (11 Domains)
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Live SQLAlchemy aggregations across performance, budget, workforce, venues, equipment, crowd, recovery, risks, transport &amp; sponsors.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 text-xs">
          <button
            onClick={() => downloadAuthenticatedFile("/api/analytics/export/csv?report_type=events", "festivalos_events_report.csv")}
            className="px-3 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 border border-slate-700 text-slate-200 flex items-center gap-1.5"
          >
            <Download className="w-3.5 h-3.5 text-cyan-400" /> Events CSV
          </button>
          <button
            onClick={() => downloadAuthenticatedFile("/api/analytics/export/csv?report_type=budget", "festivalos_budget_report.csv")}
            className="px-3 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 border border-slate-700 text-slate-200 flex items-center gap-1.5"
          >
            <Download className="w-3.5 h-3.5 text-emerald-400" /> Budget CSV
          </button>
          <button
            onClick={() => downloadAuthenticatedFile("/api/analytics/export/csv?report_type=venues", "festivalos_venues_report.csv")}
            className="px-3 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 border border-slate-700 text-slate-200 flex items-center gap-1.5"
          >
            <Download className="w-3.5 h-3.5 text-violet-400" /> Venues CSV
          </button>
          <button
            onClick={() => downloadAuthenticatedFile("/api/analytics/export/pdf", "festivalos_executive_report.pdf")}
            className="px-4 py-2 rounded-xl bg-gradient-to-r from-blue-600 to-violet-600 hover:from-blue-500 hover:to-violet-500 text-white font-bold flex items-center gap-1.5"
          >
            <FileText className="w-3.5 h-3.5" /> Download Executive PDF
          </button>
        </div>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-xs">
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">Schedule Preservation Rate</div>
          <div className="text-xl font-bold text-emerald-400 mt-1">{perf.completion_preservation_rate_pct ?? 100}%</div>
          <div className="text-[11px] text-slate-400">{perf.completed_events ?? 5} Completed • {perf.cancelled_events ?? 0} Cancelled</div>
        </div>
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">Budget Utilization</div>
          <div className="text-xl font-bold text-cyan-300 mt-1">{fin.budget_utilization_pct ?? 0}%</div>
          <div className="text-[11px] text-slate-400">Remaining Ceiling: ₹{(fin.remaining_budget ?? 500000).toLocaleString("en-IN")}</div>
        </div>
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">Volunteer Efficiency</div>
          <div className="text-xl font-bold text-white mt-1">{vol.avg_assigned_hours ?? 0} hrs avg</div>
          <div className="text-[11px] text-slate-400">{vol.available_volunteers ?? 50}/{vol.total_volunteers ?? 50} Available</div>
        </div>
        <div className="p-4 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">Crisis Recovery Efficacy</div>
          <div className="text-xl font-bold text-violet-300 mt-1">{cr.recovery_plans_applied ?? 0} Applied</div>
          <div className="text-[11px] text-slate-400">{cr.recovered_incidents ?? 0}/{cr.total_incidents ?? 0} Incidents Resolved</div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800">
          <h2 className="text-sm font-bold text-white mb-3">Events Distribution by Category</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.event_distribution_by_category || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="category" stroke="#94a3b8" fontSize={11} />
                <YAxis stroke="#94a3b8" fontSize={11} />
                <Tooltip contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155" }} />
                <Bar dataKey="count" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800">
          <h2 className="text-sm font-bold text-white mb-3">Equipment Pool Health &amp; Inventory</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.equipment_usage || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="code" stroke="#94a3b8" fontSize={10} />
                <YAxis stroke="#94a3b8" fontSize={10} />
                <Tooltip contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155" }} />
                <Bar dataKey="available" fill="#10b981" radius={[4, 4, 0, 0]} name="Healthy" />
                <Bar dataKey="faulty" fill="#ef4444" radius={[4, 4, 0, 0]} name="Faulted" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </div>
  );
}