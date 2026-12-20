"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Activity,
  AlertTriangle,
  Award,
  Bell,
  Box,
  Bus,
  Calendar,
  ChevronLeft,
  ChevronRight,
  ClipboardCheck,
  Cpu,
  DollarSign,
  FileBarChart2,
  FlaskConical,
  HeartHandshake,
  History,
  LayoutDashboard,
  MapPin,
  QrCode,
  Radio,
  RefreshCw,
  Search,
  Settings,
  ShieldAlert,
  ShieldCheck,
  Users,
  WifiOff,
  Wrench,
  Accessibility,
  Brain,
  GitFork,
  HeartPulse,
  Menu,
  Trophy,
  X,
} from "lucide-react";
import { AppProvider, useApp } from "@/hooks/useAuth";
import { apiFetch } from "@/services/api";

const NAV_GROUPS = [
  {
    title: "Command & Twin",
    items: [
      { href: "/", label: "Executive Dashboard", icon: LayoutDashboard },
      { href: "/live-ops", label: "Live Operations Center", icon: Radio },
      { href: "/digital-twin", label: "3D Digital Twin", icon: Box },
      { href: "/judge-mode", label: "Judge Mode (13-Step)", icon: Award, badge: "DEMO" },
    ],
  },
  {
    title: "Planning & Events",
    items: [
      { href: "/planner", label: "Festival Planner", icon: Calendar },
      { href: "/events", label: "Event Management", icon: ClipboardCheck },
    ],
  },
  {
    title: "AI & Crisis Recovery",
    items: [
      { href: "/explainable-ai", label: "Explainable AI Center", icon: Brain, badge: "XAI" },
      { href: "/impact-graph", label: "Crisis Impact Graph", icon: GitFork },
      { href: "/health-warnings", label: "Health & Early Warnings", icon: HeartPulse },
      { href: "/ai-center", label: "AI Intelligence Center", icon: Cpu },
      { href: "/crisis", label: "Crisis Control Room", icon: AlertTriangle },
      { href: "/simulation", label: "What-If Simulation", icon: FlaskConical },
    ],
  },
  {
    title: "Operations & Mobility",
    items: [
      { href: "/budget", label: "Budget Intelligence", icon: DollarSign },
      { href: "/volunteers", label: "Volunteer Management", icon: Users },
      { href: "/venues", label: "Venue Management", icon: MapPin },
      { href: "/equipment", label: "Equipment Management", icon: Wrench },
      { href: "/crowd", label: "Crowd Intelligence", icon: Activity },
      { href: "/transportation", label: "Transportation Mgmt", icon: Bus },
      { href: "/sponsors", label: "Sponsor Management", icon: HeartHandshake },
      { href: "/accessibility", label: "Accessibility Mgmt", icon: Accessibility },
      { href: "/registration", label: "Registration & Check-in", icon: QrCode },
      { href: "/eoc", label: "Emergency Ops Center", icon: ShieldAlert },
    ],
  },
  {
    title: "Governance & Audit",
    items: [
      { href: "/evaluation", label: "Hackathon Evaluation", icon: Trophy, badge: "SCORE" },
      { href: "/analytics", label: "Analytics and Reports", icon: FileBarChart2 },
      { href: "/decisions", label: "Decision History", icon: History },
      { href: "/audit", label: "Audit Trail", icon: ShieldCheck },
      { href: "/notifications", label: "Notifications", icon: Bell },
      { href: "/settings", label: "Settings & Integrations", icon: Settings },
    ],
  },
];

function ShellInner({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const {
    user,
    scheduleVersion,
    isOfflineFallback,
    lastSyncedAt,
    offlineBundle,
    unreadNotifications,
    changeRole,
    triggerSafeOfflineSync,
  } = useApp();

  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [syncMsg, setSyncMsg] = useState<string | null>(null);

  const handleSearch = async (q: string) => {
    setSearchQuery(q);
    if (q.trim().length < 2) {
      setSearchResults([]);
      return;
    }
    try {
      const res = await apiFetch(`/api/search?q=${encodeURIComponent(q)}`);
      setSearchResults(res.results || []);
    } catch {
      setSearchResults([]);
    }
  };

  const handleSafeSync = async () => {
    try {
      const msg = await triggerSafeOfflineSync();
      setSyncMsg(msg);
      setTimeout(() => setSyncMsg(null), 5000);
    } catch (e: any) {
      setSyncMsg(e.message || "Backend offline — serving cached bundle.");
    }
  };

  return (
    <div className="min-h-screen flex bg-[#050914] text-slate-100">
      {/* Mobile Backdrop */}
      {mobileOpen && (
        <div
          className="fixed inset-0 bg-black/60 z-40 lg:hidden"
          onClick={() => setMobileOpen(false)}
          aria-hidden="true"
        />
      )}
      {/* Collapsible Enterprise Sidebar */}
      <aside
        aria-label="Primary Operations Navigation"
        className={`${
          collapsed ? "w-16" : "w-64"
        } ${mobileOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"} fixed lg:sticky top-0 left-0 z-50 lg:z-20 shrink-0 border-r border-slate-800/80 bg-[#080e1f]/95 backdrop-blur-md flex flex-col transition-all duration-200 h-screen`}
      >
        <div className="h-16 px-3 flex items-center justify-between border-b border-slate-800/80">
          {!collapsed && (
            <div className="flex items-center gap-2.5">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-500 via-indigo-500 to-violet-600 flex items-center justify-center font-bold text-sm shadow-lg shadow-blue-500/20">
                FO
              </div>
              <div>
                <div className="text-sm font-bold tracking-wide text-white">FESTIVALOS AI</div>
                <div className="text-[10px] text-cyan-400 font-medium">AUTONOMOUS OPS OS</div>
              </div>
            </div>
          )}
          <button
            onClick={() => setCollapsed(!collapsed)}
            title="Toggle Sidebar"
            className="p-1.5 rounded-lg hover:bg-slate-800 text-slate-400 hover:text-white"
          >
            {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto py-3 px-2 space-y-4">
          {NAV_GROUPS.map((grp) => (
            <div key={grp.title}>
              {!collapsed && (
                <div className="px-2.5 mb-1.5 text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                  {grp.title}
                </div>
              )}
              <div className="space-y-0.5">
                {grp.items.map((item) => {
                  const Icon = item.icon;
                  const active = pathname === item.href;
                  return (
                    <Link
                      key={item.href}
                      href={item.href}
                      onClick={() => setMobileOpen(false)}
                      title={collapsed ? item.label : undefined}
                      className={`flex items-center justify-between px-2.5 py-2 rounded-lg text-xs font-medium transition-colors ${
                        active
                          ? "bg-gradient-to-r from-blue-600/25 to-violet-600/15 text-blue-300 border border-blue-500/30"
                          : "text-slate-400 hover:text-slate-100 hover:bg-slate-800/60"
                      }`}
                    >
                      <span className="flex items-center gap-2.5 truncate">
                        <Icon className={`w-4 h-4 shrink-0 ${active ? "text-cyan-400" : "text-slate-400"}`} />
                        {!collapsed && <span className="truncate">{item.label}</span>}
                      </span>
                      {!collapsed && item.badge && (
                        <span className="px-1.5 py-0.5 text-[9px] font-bold rounded bg-violet-500/20 text-violet-300 border border-violet-500/30">
                          {item.badge}
                        </span>
                      )}
                    </Link>
                  );
                })}
              </div>
            </div>
          ))}
        </nav>

        {!collapsed && (
          <div className="p-3 border-t border-slate-800/80 text-[11px] text-slate-400 bg-slate-950/40">
            <div className="flex items-center justify-between">
              <span className="text-slate-500">Solver Engine</span>
              <span className="text-emerald-400 font-semibold">OR-Tools CP-SAT</span>
            </div>
            <div className="flex items-center justify-between mt-1">
              <span className="text-slate-500">Active Schedule</span>
              <span className="text-cyan-300 font-mono">v{scheduleVersion}</span>
            </div>
          </div>
        )}
      </aside>

      {/* Main Command Workspace */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Top Navigation Bar */}
        <header className="h-16 px-6 border-b border-slate-800/80 bg-[#080e1f]/90 backdrop-blur-md sticky top-0 z-30 flex items-center justify-between gap-4">
          {/* Festival Selector & Schedule Version */}
          <div className="flex items-center gap-2.5">
            <button
              type="button"
              onClick={() => setMobileOpen(!mobileOpen)}
              aria-label="Toggle navigation menu"
              className="lg:hidden p-2 rounded-lg bg-slate-900 border border-slate-800 text-slate-300 hover:text-white"
            >
              {mobileOpen ? <X className="w-4 h-4" /> : <Menu className="w-4 h-4" />}
            </button>
            <select
              aria-label="Festival Selector"
              className="bg-slate-900 border border-slate-700/80 rounded-lg px-3 py-1.5 text-xs font-semibold text-slate-100 focus:outline-none focus:border-blue-500"
              defaultValue="AURA-2027"
            >
              <option value="AURA-2027">AURA 2027 (5,000 Attendees • 30 Events)</option>
            </select>
            <span className="hidden md:inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-mono bg-blue-500/10 text-cyan-300 border border-blue-500/25">
              Schedule v{scheduleVersion}
            </span>
          </div>

          {/* Global Search */}
          <div className="relative flex-1 max-w-md">
            <div className="relative">
              <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => handleSearch(e.target.value)}
                placeholder="Global search events, venues, volunteers, incidents..."
                className="w-full bg-slate-900/90 border border-slate-800 rounded-lg pl-8 pr-3 py-1.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-blue-500"
              />
            </div>
            {searchResults.length > 0 && (
              <div className="absolute left-0 right-0 mt-1.5 bg-slate-900 border border-slate-700 rounded-xl shadow-2xl overflow-hidden z-50 max-h-72 overflow-y-auto">
                {searchResults.map((r, idx) => (
                  <button
                    key={`${r.type}-${r.code}-${idx}`}
                    onClick={() => {
                      setSearchResults([]);
                      setSearchQuery("");
                      router.push(r.route);
                    }}
                    className="w-full text-left px-3.5 py-2.5 hover:bg-slate-800 border-b border-slate-800/60 last:border-none flex items-center justify-between"
                  >
                    <div>
                      <div className="text-xs font-semibold text-white">
                        <span className="text-cyan-400 font-mono mr-1.5">{r.code}</span>
                        {r.title}
                      </div>
                      <div className="text-[11px] text-slate-400">{r.subtitle}</div>
                    </div>
                    <span className="text-[10px] uppercase px-1.5 py-0.5 rounded bg-slate-800 text-slate-300">
                      {r.type}
                    </span>
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Right Controls: Offline Sync, Notifications, RBAC Role Profile */}
          <div className="flex items-center gap-3">
            <button
              onClick={handleSafeSync}
              title={lastSyncedAt ? `Last synced: ${lastSyncedAt}` : "Sync state"}
              className={`flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-[11px] font-medium border ${
                isOfflineFallback
                  ? "bg-amber-500/15 border-amber-500/40 text-amber-300"
                  : "bg-emerald-500/10 border-emerald-500/25 text-emerald-300 hover:bg-emerald-500/20"
              }`}
            >
              {isOfflineFallback ? <WifiOff className="w-3.5 h-3.5" /> : <RefreshCw className="w-3.5 h-3.5" />}
              <span className="hidden xl:inline">{isOfflineFallback ? "Offline Cache Active" : "Synced"}</span>
            </button>

            <Link
              href="/notifications"
              className="relative p-2 rounded-lg bg-slate-900 border border-slate-800 hover:border-slate-700 text-slate-300"
              title="Smart Notification Center"
            >
              <Bell className="w-4 h-4" />
              {unreadNotifications > 0 && (
                <span className="absolute -top-1 -right-1 px-1.5 min-w-[18px] h-[18px] rounded-full bg-blue-600 text-[10px] font-bold text-white flex items-center justify-center">
                  {unreadNotifications}
                </span>
              )}
            </Link>

            {/* RBAC Role Persona Selector */}
            <div className="flex items-center gap-2 bg-slate-900 border border-slate-800 rounded-lg px-2.5 py-1">
              <div className="text-right hidden sm:block">
                <div className="text-[11px] font-semibold text-white leading-tight">
                  {user?.username || "organizer"}
                </div>
                <div className="text-[10px] text-cyan-400 uppercase font-mono leading-tight">
                  RBAC: {user?.role || "organizer"}
                </div>
              </div>
              <select
                aria-label="Switch Active RBAC Role"
                value={user?.role || "organizer"}
                onChange={(e) => changeRole(e.target.value)}
                className="bg-slate-800 text-xs text-slate-100 rounded px-2 py-1 border border-slate-700 focus:outline-none"
              >
                <option value="organizer">Organizer (Approver)</option>
                <option value="admin">Admin (Full Ops)</option>
                <option value="finance">Finance Controller</option>
                <option value="volunteer">Volunteer Operator</option>
                <option value="judge">Judge (Read-Only)</option>
              </select>
            </div>
          </div>
        </header>

        {/* Offline / Sync Banner if active */}
        {isOfflineFallback && (
          <div className="bg-amber-500/15 border-b border-amber-500/30 px-6 py-2 text-xs text-amber-200 flex items-center justify-between">
            <span>
              <strong>STALE DATA WARNING (Offline Resilience Mode):</strong> Backend unreachable. Displaying cached Schedule v
              {offlineBundle?.schedule_version || 1} & approved emergency procedures from {lastSyncedAt || "local cache"}.
            </span>
            <button
              onClick={handleSafeSync}
              className="px-2.5 py-1 rounded bg-amber-500/30 hover:bg-amber-500/40 text-white font-semibold"
            >
              Attempt Safe Reconnect
            </button>
          </div>
        )}
        {syncMsg && (
          <div className="bg-blue-600/20 border-b border-blue-500/40 px-6 py-2 text-xs text-cyan-200">
            {syncMsg}
          </div>
        )}

        <main className="flex-1 p-6 overflow-x-hidden">{children}</main>
      </div>
    </div>
  );
}

export default function AppShell({ children }: { children: React.ReactNode }) {
  return (
    <AppProvider>
      <ShellInner>{children}</ShellInner>
    </AppProvider>
  );
}