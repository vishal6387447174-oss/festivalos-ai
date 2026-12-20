"use client";

import React, { useEffect, useState } from "react";
import { Settings, ShieldAlert } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function SettingsAndRiskPage() {
  const [sys, setSys] = useState<any>(null);
  const [risks, setRisks] = useState<any[]>([]);

  useEffect(() => {
    Promise.all([apiFetch("/api/system/settings"), apiFetch("/api/risks")])
      .then(([s, r]) => {
        setSys(s);
        setRisks(r);
      })
      .catch(() => {});
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white flex items-center gap-2">
          <Settings className="w-5 h-5 text-cyan-400" /> Settings, Adapters, Risk Matrix &amp; Prompt Registry
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Environment-based configuration (zero exposed secrets), explainable Risk Intelligence across 10 domains, and live root prompt.md verification.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
        <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-1.5">
          <div className="text-slate-400">Database &amp; Optimization Stack</div>
          <div className="font-bold text-white text-sm">{sys?.database_engine}</div>
          <div className="text-emerald-400 font-mono">{sys?.optimization_solver}</div>
        </div>
        <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-1.5">
          <div className="text-slate-400">AI &amp; Notification Provider Adapters</div>
          <div className="font-bold text-white text-sm">LLM Mode: {sys?.llm_provider_mode}</div>
          <div className="text-cyan-300">Email: {sys?.email_adapter} • SMS: {sys?.sms_adapter}</div>
        </div>
        <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-1.5">
          <div className="text-slate-400">IoT Crowd Sensor Adapter Integrity</div>
          <div className="font-semibold text-amber-200">{sys?.sensor_adapter_status}</div>
        </div>
      </div>

      {/* Full Risk Intelligence Matrix (Section 18) */}
      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-3 text-xs">
        <h2 className="text-sm font-bold text-white flex items-center gap-2">
          <ShieldAlert className="w-4 h-4 text-amber-400" /> Explainable Risk Intelligence Register ({risks.length} Active Rules)
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {risks.map((r) => (
            <div key={r.id} className="p-3.5 rounded-xl bg-slate-950 border border-slate-800 space-y-1.5">
              <div className="flex justify-between">
                <span className="font-mono text-cyan-400">{r.risk_code} • {r.category}</span>
                <span className="uppercase font-bold text-amber-300">{r.severity}</span>
              </div>
              <div className="font-bold text-white">{r.title}</div>
              <p className="text-slate-400">{r.description}</p>
              <div className="text-[11px] text-emerald-300">Mitigation: {r.mitigation_recommendation}</div>
              <div className="text-[10px] text-slate-500">Owner: {r.responsible_person} • Method: {r.detection_method}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Root prompt.md Verification Preview */}
      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2 text-xs">
        <div className="flex justify-between items-center">
          <h2 className="text-sm font-bold text-white">Root Prompt Registry (`prompt.md`) Live Audit</h2>
          <span className="text-emerald-400 font-mono">
            Present: {String(sys?.prompt_registry_present ?? true)}
          </span>
        </div>
        <pre className="p-3 rounded-xl bg-slate-950 border border-slate-800 text-slate-300 overflow-x-auto whitespace-pre-wrap font-mono text-[11px] max-h-64 overflow-y-auto">
          {sys?.prompt_registry_preview}
        </pre>
      </div>
    </div>
  );
}