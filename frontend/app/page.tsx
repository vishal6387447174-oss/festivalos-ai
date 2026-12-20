"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import {
  Activity,
  AlertTriangle,
  Award,
  Box,
  Calendar,
  CheckCircle2,
  Clock,
  Cpu,
  DollarSign,
  MapPin,
  ShieldAlert,
  TrendingUp,
  Users,
  Wrench,
  XCircle,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { apiFetch } from "@/services/api";
import { useApp } from "@/hooks/useAuth";

export default function ExecutiveDashboardPage() {
  const { isOfflineFallback, offlineBundle } = useApp();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    apiFetch("/api/dashboard/executive")
      .then((res) => setData(res))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (loading && !data) {
    return (
      <div className="space-y-4 animate-pulse">
        <div className="h-20 rounded-2xl bg-slate-900/70 border border-slate-800" />
        <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-3">
          {Array.from({ length: 14 }).map((_, i) => (
            <div key={i} className="h-24 rounded-xl bg-slate-900/70 border border-slate-800" />
          ))}
        </div>
      </div>
    );
  }

  if (!data && isOfflineFallback && offlineBundle) {
    return (
      <div className="space-y-4">
        <div className="p-5 rounded-2xl bg-amber-950/30 border border-amber-500/40">
          <h1 className="text-lg font-bold text-amber-200">Offline Resilience Operational Fallback</h1>
          <p className="text-xs text-amber-100/80 mt-1">
            Displaying cached Schedule v{offlineBundle.schedule_version} ({offlineBundle.cached_schedules?.length || 0} events) and approved emergency SOPs.
          </p>
        </div>
      </div>
    );
  }

  const k = data?.kpis || {};
  const health = data?.operational_health_score ?? 100;

  const kpiCards = [
    { label: "Total Events", value: k.total_events ?? 30, sub: "3-Day Master Plan", href: "/events", icon: Calendar, color: "text-blue-400" },
    { label: "Completed Events", value: k.completed_events ?? 5, sub: "Immutable (HC-12)", href: "/events", icon: CheckCircle2, color: "text-emerald-400" },
    { label: "Upcoming / Active", value: k.upcoming_events ?? 25, sub: "Scheduled Live", href: "/planner", icon: TrendingUp, color: "text-cyan-400" },
    { label: "Delayed Events", value: k.delayed_events ?? 0, sub: "Shifted Slots", href: "/events", icon: Clock, color: "text-amber-400" },
    { label: "Cancelled Events", value: k.cancelled_events ?? 0, sub: "Crisis Triage", href: "/crisis", icon: XCircle, color: "text-red-400" },
    { label: "At-Risk Events", value: k.at_risk_events ?? 0, sub: "Needs Recovery", href: "/crisis", icon: AlertTriangle, color: "text-orange-400" },
    { label: "Total Attendees", value: (k.total_attendees ?? 5000).toLocaleString("en-IN"), sub: `${(k.checked_in_attendees ?? 0).toLocaleString("en-IN")} Event Check-ins`, href: "/crowd", icon: Users, color: "text-violet-400" },
    { label: "Volunteer Availability", value: `${k.volunteer_available ?? 50}/${k.volunteer_total ?? 50}`, sub: "Active Workforce", href: "/volunteers", icon: Users, color: "text-teal-400" },
    { label: "Venue Utilization", value: `${k.venue_utilization_pct ?? 0}%`, sub: `${k.open_venues ?? 10}/${k.total_venues ?? 10} Open`, href: "/venues", icon: MapPin, color: "text-indigo-400" },
    { label: "Remaining Budget", value: `₹${((k.remaining_budget_inr ?? 500000) / 1000).toFixed(0)}k`, sub: `${k.budget_utilization_pct ?? 0}% Total Utilized`, href: "/budget", icon: DollarSign, color: "text-emerald-300" },
    { label: "Equipment Healthy", value: `${k.equipment_availability_pct ?? 100}%`, sub: `${k.equipment_available_units ?? 0}/${k.equipment_total_units ?? 0} Units`, href: "/equipment", icon: Wrench, color: "text-sky-400" },
    { label: "Open Incidents", value: k.open_incidents ?? 0, sub: "Crisis Control Room", href: "/crisis", icon: ShieldAlert, color: k.open_incidents > 0 ? "text-red-400" : "text-slate-300" },
    { label: "Pending Approvals", value: k.pending_approvals ?? 0, sub: "Human Gate Required", href: "/decisions", icon: Activity, color: k.pending_approvals > 0 ? "text-amber-300" : "text-slate-300" },
    { label: "AI Recommendations", value: data?.ai_recommendations?.length ?? 0, sub: "13-Agent Ecosystem", href: "/ai-center", icon: Cpu, color: "text-purple-400" },
  ];

  return (
    <div className="space-y-6">
      {/* Command Header */}
      <div className="p-5 rounded-2xl bg-gradient-to-r from-[#0b152c] via-[#101c3a] to-[#161738] border border-slate-800/90 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="text-xs font-mono text-cyan-400 uppercase tracking-wider">
            Executive Command Center • {data?.festival?.code || "AURA-2027"} • Schedule v{data?.festival?.schedule_version || 1}
          </div>
          <h1 className="text-2xl font-bold text-white mt-0.5">
            {data?.festival?.name || "AURA 2027 — Annual Techno-Cultural Convergence"}
          </h1>
          <p className="text-xs text-slate-300 mt-1">
            Plan Smarter. Respond Faster. Run Perfect Festivals. — Real-time relational telemetry + Google OR-Tools CP-SAT + 13 AI Specialists.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <div className="px-4 py-2.5 rounded-xl bg-slate-950/80 border border-slate-800 text-right">
            <div className="text-[10px] uppercase tracking-wider text-slate-400">Operational Health</div>
            <div
              className={`text-xl font-extrabold ${
                health >= 85 ? "text-emerald-400" : health >= 65 ? "text-amber-400" : "text-red-400"
              }`}
            >
              {health} / 100
            </div>
          </div>

          <Link
            href="/judge-mode"
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-blue-600 to-violet-600 hover:from-blue-500 hover:to-violet-500 text-xs font-bold text-white shadow-lg shadow-blue-600/20"
          >
            <Award className="w-4 h-4" /> Launch 13-Step Judge Mode
          </Link>

          <Link
            href="/digital-twin"
            className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-slate-900 hover:bg-slate-800 border border-slate-700 text-xs font-semibold text-cyan-300"
          >
            <Box className="w-4 h-4" /> Open 3D Twin
          </Link>
        </div>
      </div>

      {/* 14 Clickable KPI Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 xl:grid-cols-7 gap-3">
        {kpiCards.map((card) => {
          const Icon = card.icon;
          return (
            <Link
              key={card.label}
              href={card.href}
              className="group p-3.5 rounded-xl bg-slate-900/75 hover:bg-slate-800/80 border border-slate-800/90 hover:border-blue-500/40 transition-all"
            >
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-medium text-slate-400 group-hover:text-slate-200 truncate">
                  {card.label}
                </span>
                <Icon className={`w-4 h-4 shrink-0 ${card.color}`} />
              </div>
              <div className="text-xl font-bold text-white mt-2">{card.value}</div>
              <div className="text-[10px] text-slate-400 mt-0.5 truncate">{card.sub}</div>
            </Link>
          );
        })}
      </div>

      {/* Primary Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Event Completion Chart */}
        <div className="lg:col-span-4 p-4 rounded-2xl bg-slate-900/75 border border-slate-800">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-bold text-white">Event Completion & Status</h2>
            <Link href="/events" className="text-[11px] text-cyan-400 hover:underline">
              Details →
            </Link>
          </div>
          <div className="h-56">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data?.charts?.event_completion || []}
                  dataKey="value"
                  nameKey="name"
                  innerRadius={50}
                  outerRadius={78}
                  paddingAngle={3}
                >
                  {(data?.charts?.event_completion || []).map((entry: any, idx: number) => (
                    <Cell key={idx} fill={entry.fill} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", fontSize: "12px" }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="flex flex-wrap gap-2 justify-center text-[11px]">
            {(data?.charts?.event_completion || []).map((c: any) => (
              <span key={c.name} className="flex items-center gap-1 text-slate-300">
                <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: c.fill }} />
                {c.name}: <strong>{c.value}</strong>
              </span>
            ))}
          </div>
        </div>

        {/* Venue Occupancy Visualization */}
        <div className="lg:col-span-4 p-4 rounded-2xl bg-slate-900/75 border border-slate-800">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-bold text-white">Campus Venue Occupancy vs Capacity</h2>
            <Link href="/venues" className="text-[11px] text-cyan-400 hover:underline">
              10 Venues →
            </Link>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.charts?.venue_occupancy || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="code" stroke="#94a3b8" fontSize={10} />
                <YAxis stroke="#94a3b8" fontSize={10} />
                <Tooltip contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", fontSize: "12px" }} />
                <Bar dataKey="capacity" fill="#1e3a8a" radius={[4, 4, 0, 0]} name="Capacity" />
                <Bar dataKey="occupancy" fill="#06b6d4" radius={[4, 4, 0, 0]} name="Live Occupancy" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Budget Distribution Chart */}
        <div className="lg:col-span-4 p-4 rounded-2xl bg-slate-900/75 border border-slate-800">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-bold text-white">Budget Allocation Distribution (INR)</h2>
            <Link href="/budget" className="text-[11px] text-cyan-400 hover:underline">
              Ledger →
            </Link>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.charts?.budget_distribution || []} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis type="number" stroke="#94a3b8" fontSize={10} />
                <YAxis dataKey="name" type="category" stroke="#94a3b8" fontSize={10} width={96} />
                <Tooltip contentStyle={{ backgroundColor: "#0f172a", borderColor: "#334155", fontSize: "12px" }} />
                <Bar dataKey="amount" fill="#8b5cf6" radius={[0, 4, 4, 0]} name="INR" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Secondary Row: Workforce, Risk Heatmap, Recent AI Decisions & Activity Timeline */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        {/* Risk Heatmap */}
        <div className="lg:col-span-4 p-4 rounded-2xl bg-slate-900/75 border border-slate-800">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-bold text-white">Explainable Risk Heatmap</h2>
            <Link href="/settings" className="text-[11px] text-cyan-400 hover:underline">
              Full Risk Matrix →
            </Link>
          </div>
          <div className="space-y-2 max-h-72 overflow-y-auto">
            {(data?.risk_heatmap || []).map((r: any) => (
              <div
                key={r.code}
                className="p-2.5 rounded-xl bg-slate-950/70 border border-slate-800 flex items-start justify-between gap-2 text-xs"
              >
                <div>
                  <div className="font-mono text-[10px] text-slate-400">
                    {r.code} • {r.category}
                  </div>
                  <div className="font-semibold text-slate-100 mt-0.5">{r.title}</div>
                </div>
                <span
                  className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase shrink-0 ${
                    r.severity === "critical"
                      ? "bg-red-500/20 text-red-300 border border-red-500/40"
                      : r.severity === "high"
                      ? "bg-orange-500/20 text-orange-300 border border-orange-500/40"
                      : "bg-amber-500/15 text-amber-300 border border-amber-500/30"
                  }`}
                >
                  {r.severity}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Recent AI Agent Decisions */}
        <div className="lg:col-span-4 p-4 rounded-2xl bg-slate-900/75 border border-slate-800">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-bold text-white">Recent AI Specialist Decisions</h2>
            <Link href="/ai-center" className="text-[11px] text-cyan-400 hover:underline">
              13 Agents →
            </Link>
          </div>
          <div className="space-y-2 max-h-72 overflow-y-auto">
            {(data?.ai_recommendations || []).length > 0 ? (
              data.ai_recommendations.map((ar: any) => (
                <div key={ar.id} className="p-2.5 rounded-xl bg-slate-950/70 border border-slate-800 text-xs">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-cyan-300">{ar.agent_name}</span>
                    <span className="text-[10px] text-slate-400">
                      Uncertainty: {Math.round((ar.uncertainty_score || 0) * 100)}%
                    </span>
                  </div>
                  <p className="text-slate-300 mt-1 text-[11px] leading-relaxed">{ar.recommendation}</p>
                </div>
              ))
            ) : (
              <div className="text-xs text-slate-400 p-4 rounded-xl bg-slate-950/50 border border-slate-800">
                Baseline nominal. Visit <Link href="/ai-center" className="text-cyan-400 underline">AI Intelligence Center</Link> or trigger a Crisis to run all 13 specialist agents.
              </div>
            )}
          </div>
        </div>

        {/* Live Activity & Audit Timeline */}
        <div className="lg:col-span-4 p-4 rounded-2xl bg-slate-900/75 border border-slate-800">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-bold text-white">Live Operational Audit Timeline</h2>
            <Link href="/audit" className="text-[11px] text-cyan-400 hover:underline">
              Audit Trail →
            </Link>
          </div>
          <div className="space-y-2 max-h-72 overflow-y-auto">
            {(data?.live_activity_timeline || []).map((act: any) => (
              <div key={act.id} className="p-2.5 rounded-xl bg-slate-950/70 border border-slate-800 text-xs">
                <div className="flex items-center justify-between text-[10px] text-slate-400">
                  <span className="font-mono text-blue-300">{act.action}</span>
                  <span>{act.actor} ({act.role})</span>
                </div>
                <div className="text-slate-200 text-[11px] mt-0.5">{act.summary}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}