"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { AnimatePresence, motion } from "framer-motion";
import {
  AlertCircle,
  Award,
  Box,
  CalendarRange,
  CheckCircle2,
  Cpu,
  Palette,
  RotateCcw,
  Sparkles,
  Wallet,
  X,
} from "lucide-react";
import { PlannerProvider, usePlanner } from "@/hooks/usePlanner";
import { formatINR } from "@/services/api";

const NAV_TABS = [
  { href: "/", label: "Pipeline Studio", icon: Sparkles },
  { href: "/timetable", label: "Timetable & Staffing", icon: CalendarRange },
  { href: "/campus-3d", label: "3D Campus Graphic", icon: Box },
  { href: "/scorecard", label: "100-Pt Case Score", icon: Award },
];

const CANVAS_THEMES = [
  { id: "pearl", label: "Sky Pearl", swatch: "bg-[#dbe6fd]" },
  { id: "warm", label: "Ivory Sand", swatch: "bg-[#efe5d5]" },
  { id: "lavender", label: "Iris Mist", swatch: "bg-[#e4dcfb]" },
] as const;

function ShellInner({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { state, busy, resetPlan, toast, clearToast } = usePlanner();
  const [canvasTheme, setCanvasTheme] = useState<string>("pearl");

  useEffect(() => {
    document.documentElement.setAttribute("data-canvas", canvasTheme);
  }, [canvasTheme]);

  const fest = state?.festival;
  const fin = state?.financials;
  const score = state?.case_score?.total_score ?? 100;
  const availBudget = fin?.available_budget_inr ?? 500000;
  const remFunds = fin?.remaining_funds_inr ?? 109000;
  const budgetTight = availBudget < 500000;

  return (
    <div className="min-h-screen flex flex-col bg-architectural-grid">
      {/* Crisp Frosted White Executive Header */}
      <header className="sticky top-0 z-40 border-b border-slate-200/90 bg-white/90 backdrop-blur-xl shadow-[0_4px_24px_-8px_rgba(15,23,42,0.08)]">
        <div className="max-w-[1520px] mx-auto px-4 sm:px-6">
          <div className="h-16 flex items-center justify-between gap-4">
            {/* Brand Identity */}
            <Link href="/" className="flex items-center gap-3 group shrink-0">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-600 via-violet-600 to-blue-600 flex items-center justify-center shadow-md shadow-indigo-500/25">
                <Cpu className="w-5 h-5 text-white group-hover:rotate-12 transition-transform" />
              </div>
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-extrabold tracking-tight text-slate-900">FESTIVALOS</span>
                  <span className="px-2 py-0.5 rounded-md text-[10px] font-mono font-bold bg-indigo-50 text-indigo-700 border border-indigo-200">
                    CP-SAT v{fest?.schedule_version ?? 1}
                  </span>
                </div>
                <div className="text-[11px] font-medium text-slate-500 hidden sm:block">
                  5,000 Attendees · 50 Volunteers · 10 Venues · 30 Events
                </div>
              </div>
            </Link>

            {/* 4 Distinct Navigation Tabs */}
            <nav aria-label="Primary Workspace Views" className="hidden lg:flex items-center gap-1 p-1.5 rounded-2xl bg-slate-100/90 border border-slate-200/80">
              {NAV_TABS.map((tab) => {
                const Icon = tab.icon;
                const active = pathname === tab.href;
                return (
                  <Link
                    key={tab.href}
                    href={tab.href}
                    className={`relative px-4 py-1.5 rounded-xl text-xs font-bold transition-colors flex items-center gap-2 ${
                      active ? "text-white" : "text-slate-600 hover:text-slate-900"
                    }`}
                  >
                    {active && (
                      <motion.div
                        layoutId="activeNavPill"
                        transition={{ type: "spring", stiffness: 420, damping: 32 }}
                        className="absolute inset-0 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 shadow-md shadow-indigo-600/25"
                      />
                    )}
                    <Icon className={`w-3.5 h-3.5 relative z-10 ${active ? "text-cyan-200" : "text-slate-500"}`} />
                    <span className="relative z-10">{tab.label}</span>
                  </Link>
                );
              })}
            </nav>

            {/* Right Metrics, Canvas Tone Picker & Reset */}
            <div className="flex items-center gap-2 shrink-0">
              {/* Background Tone Picker */}
              <div className="hidden xl:flex items-center gap-1 px-2 py-1.5 rounded-xl bg-slate-100 border border-slate-200" title="Switch Background Tone">
                <Palette className="w-3.5 h-3.5 text-slate-500 mr-0.5" />
                {CANVAS_THEMES.map((t) => (
                  <button
                    key={t.id}
                    type="button"
                    onClick={() => setCanvasTheme(t.id)}
                    title={`Background: ${t.label}`}
                    className={`w-5 h-5 rounded-full border transition-transform ${t.swatch} ${
                      canvasTheme === t.id ? "ring-2 ring-indigo-600 scale-110 border-white" : "border-slate-300 opacity-80 hover:opacity-100"
                    }`}
                  />
                ))}
              </div>

              <div
                className={`hidden md:flex items-center gap-2 px-3 py-1.5 rounded-xl border text-xs tabular-nums ${
                  budgetTight
                    ? "bg-amber-50 border-amber-300 text-amber-900"
                    : "bg-indigo-50/80 border-indigo-200 text-indigo-950"
                }`}
              >
                <Wallet className={`w-3.5 h-3.5 ${budgetTight ? "text-amber-600" : "text-indigo-600"}`} />
                <div>
                  <div className="text-[10px] uppercase tracking-wider font-semibold text-slate-500 leading-none">
                    Ceiling {formatINR(availBudget)}
                  </div>
                  <div className="font-mono font-extrabold text-xs mt-0.5">
                    {formatINR(remFunds)} <span className="text-[10px] font-normal text-slate-500">left</span>
                  </div>
                </div>
              </div>

              <Link
                href="/scorecard"
                className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-emerald-50 hover:bg-emerald-100/80 border border-emerald-300 transition-colors tabular-nums"
              >
                <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
                <div>
                  <div className="text-[10px] uppercase tracking-wider font-bold text-emerald-700 leading-none">Case Score</div>
                  <div className="font-mono font-extrabold text-xs text-emerald-900 mt-0.5">{score} / 100</div>
                </div>
              </Link>

              <button
                type="button"
                disabled={busy}
                onClick={resetPlan}
                title="Reset to Starting Plan v1 (₹5,00,000)"
                className="flex items-center gap-1.5 px-3 py-2 rounded-xl bg-slate-900 hover:bg-indigo-950 disabled:opacity-50 text-xs font-bold text-white shadow-sm transition-all"
              >
                <RotateCcw className={`w-3.5 h-3.5 text-cyan-300 ${busy ? "animate-spin" : ""}`} />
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
                  className={`shrink-0 px-3 py-1.5 rounded-lg text-xs font-bold flex items-center gap-1.5 border ${
                    active
                      ? "bg-indigo-600 border-indigo-600 text-white"
                      : "bg-white border-slate-200 text-slate-600"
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
              className={`px-4 py-2.5 rounded-xl border text-xs flex items-center justify-between gap-3 shadow-md ${
                toast.type === "ok"
                  ? "bg-emerald-50 border-emerald-300 text-emerald-950"
                  : "bg-rose-50 border-rose-300 text-rose-950"
              }`}
            >
              <span className="flex items-center gap-2 font-semibold">
                {toast.type === "ok" ? (
                  <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
                ) : (
                  <AlertCircle className="w-4 h-4 text-rose-600 shrink-0" />
                )}
                {toast.text}
              </span>
              <button onClick={clearToast} className="text-slate-500 hover:text-slate-900">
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
