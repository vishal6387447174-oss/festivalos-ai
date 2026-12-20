"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { AnimatePresence, motion } from "framer-motion";
import {
  Award,
  Box,
  CalendarRange,
  CheckCircle2,
  Cpu,
  RotateCcw,
  Sparkles,
  Wallet,
  X,
  AlertCircle,
} from "lucide-react";
import { PlannerProvider, usePlanner } from "@/hooks/usePlanner";
import { formatINR } from "@/services/api";

const NAV_TABS = [
  { href: "/", label: "Pipeline Studio", sub: "Sequential Updates", icon: Sparkles },
  { href: "/timetable", label: "Timetable & Staffing", sub: "Gantt & 50 Volunteers", icon: CalendarRange },
  { href: "/campus-3d", label: "3D Campus Graphic", sub: "10 Rooms & Relocations", icon: Box },
  { href: "/scorecard", label: "100-Pt Case Score", sub: "Rubric & Change Log", icon: Award },
];

function ShellInner({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { state, busy, resetPlan, toast, clearToast } = usePlanner();

  const fest = state?.festival;
  const fin = state?.financials;
  const score = state?.case_score?.total_score ?? 100;
  const availBudget = fin?.available_budget_inr ?? 500000;
  const remFunds = fin?.remaining_funds_inr ?? 109000;
  const budgetTight = availBudget < 500000;

  return (
    <div className="min-h-screen flex flex-col bg-architectural-grid">
      {/* Executive Top Command Header */}
      <header className="sticky top-0 z-40 border-b border-white/[0.08] bg-[#040918]/85 backdrop-blur-2xl">
        <div className="max-w-[1520px] mx-auto px-4 sm:px-6">
          <div className="h-16 flex items-center justify-between gap-4">
            {/* Brand Identity */}
            <Link href="/" className="flex items-center gap-3 group shrink-0">
              <div className="relative w-10 h-10 rounded-xl bg-gradient-to-br from-cyan-400 via-blue-600 to-violet-600 p-[1px] shadow-lg shadow-cyan-500/20">
                <div className="w-full h-full rounded-[11px] bg-[#060d21] flex items-center justify-center">
                  <Cpu className="w-5 h-5 text-cyan-300 group-hover:rotate-12 transition-transform" />
                </div>
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-extrabold tracking-tight text-white">FESTIVALOS</span>
                  <span className="px-1.5 py-0.5 rounded-md text-[10px] font-mono font-semibold bg-cyan-500/15 text-cyan-300 border border-cyan-400/25">
                    CP-SAT v{fest?.schedule_version ?? 1}
                  </span>
                </div>
                <div className="text-[11px] text-slate-400 hidden sm:block">
                  5,000 Attendees · 50 Volunteers · 10 Venues · 30 Events
                </div>
              </div>
            </Link>

            {/* 4 Focused Navigation Tabs */}
            <nav aria-label="Primary Workspace Views" className="hidden lg:flex items-center gap-1 p-1 rounded-2xl bg-slate-950/80 border border-white/[0.07]">
              {NAV_TABS.map((tab) => {
                const Icon = tab.icon;
                const active = pathname === tab.href;
                return (
                  <Link
                    key={tab.href}
                    href={tab.href}
                    className={`relative px-3.5 py-1.5 rounded-xl text-xs font-semibold transition-colors flex items-center gap-2 ${
                      active ? "text-white" : "text-slate-400 hover:text-slate-200"
                    }`}
                  >
                    {active && (
                      <motion.div
                        layoutId="activeNavPill"
                        transition={{ type: "spring", stiffness: 420, damping: 32 }}
                        className="absolute inset-0 rounded-xl bg-gradient-to-r from-cyan-500/20 via-blue-600/25 to-violet-600/20 border border-cyan-400/35 shadow-inner"
                      />
                    )}
                    <Icon className={`w-3.5 h-3.5 relative z-10 ${active ? "text-cyan-300" : "text-slate-400"}`} />
                    <span className="relative z-10">{tab.label}</span>
                  </Link>
                );
              })}
            </nav>

            {/* Live Budget, Score & Reset Controls */}
            <div className="flex items-center gap-2.5 shrink-0">
              <div
                className={`hidden md:flex items-center gap-2 px-3 py-1.5 rounded-xl border text-xs tabular-nums ${
                  budgetTight
                    ? "bg-amber-500/10 border-amber-400/30 text-amber-200"
                    : "bg-slate-900/80 border-white/[0.08] text-slate-200"
                }`}
              >
                <Wallet className={`w-3.5 h-3.5 ${budgetTight ? "text-amber-400" : "text-cyan-400"}`} />
                <div>
                  <div className="text-[10px] uppercase tracking-wider text-slate-400 leading-none">
                    Ceiling {formatINR(availBudget)}
                  </div>
                  <div className="font-mono font-bold text-xs mt-0.5">
                    {formatINR(remFunds)} <span className="text-[10px] font-normal text-slate-400">left</span>
                  </div>
                </div>
              </div>

              <Link
                href="/scorecard"
                className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-emerald-500/10 hover:bg-emerald-500/15 border border-emerald-400/30 transition-colors tabular-nums"
              >
                <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                <div>
                  <div className="text-[10px] uppercase tracking-wider text-emerald-300/80 leading-none">Case Score</div>
                  <div className="font-mono font-extrabold text-xs text-emerald-300 mt-0.5">{score} / 100</div>
                </div>
              </Link>

              <button
                type="button"
                disabled={busy}
                onClick={resetPlan}
                title="Reset to Starting Plan v1 (₹5,00,000)"
                className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 disabled:opacity-50 border border-white/[0.1] text-xs font-semibold text-slate-200 transition-all"
              >
                <RotateCcw className={`w-3.5 h-3.5 text-cyan-400 ${busy ? "animate-spin" : ""}`} />
                <span className="hidden sm:inline">Reset v1</span>
              </button>
            </div>
          </div>

          {/* Mobile Sub-Nav */}
          <div className="flex lg:hidden items-center gap-1.5 pb-2.5 overflow-x-auto">
            {NAV_TABS.map((tab) => {
              const Icon = tab.icon;
              const active = pathname === tab.href;
              return (
                <Link
                  key={tab.href}
                  href={tab.href}
                  className={`shrink-0 px-3 py-1.5 rounded-lg text-xs font-semibold flex items-center gap-1.5 border ${
                    active
                      ? "bg-cyan-500/20 border-cyan-400/40 text-cyan-200"
                      : "bg-slate-900/70 border-white/[0.06] text-slate-400"
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  {tab.label}
                </Link>
              );
            })}
          </div>
        </div>
      </header>

      {/* Live Solver Toast Banner */}
      <AnimatePresence>
        {toast && (
          <motion.div
            initial={{ opacity: 0, y: -12 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -12 }}
            className="max-w-[1520px] w-full mx-auto px-4 sm:px-6 pt-3"
          >
            <div
              className={`px-4 py-2.5 rounded-xl border text-xs flex items-center justify-between gap-3 backdrop-blur-xl ${
                toast.type === "ok"
                  ? "bg-cyan-950/60 border-cyan-400/35 text-cyan-100"
                  : "bg-rose-950/60 border-rose-400/35 text-rose-100"
              }`}
            >
              <span className="flex items-center gap-2 font-medium">
                {toast.type === "ok" ? (
                  <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
                ) : (
                  <AlertCircle className="w-4 h-4 text-rose-400 shrink-0" />
                )}
                {toast.text}
              </span>
              <button onClick={clearToast} className="text-slate-400 hover:text-white">
                <X className="w-3.5 h-3.5" />
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Workspace Content */}
      <main className="flex-1 max-w-[1520px] w-full mx-auto px-4 sm:px-6 py-6">{children}</main>
    </div>
  );
}

export default function AppShell({ children }: { children: React.ReactNode }) {
  return (
    <PlannerProvider>
      <ShellInner>{children}</ShellInner>
    </PlannerProvider>
  );
}
