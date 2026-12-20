"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Radio, RefreshCw, ShieldCheck, Wifi } from "lucide-react";
import { WS_URL, apiFetch } from "@/services/api";
import { useApp } from "@/hooks/useAuth";

export default function LiveOpsPage() {
  const { offlineBundle, triggerSafeOfflineSync } = useApp();
  const [exec, setExec] = useState<any>(null);
  const [events, setEvents] = useState<any[]>([]);
  const [wsConnected, setWsConnected] = useState(false);
  const [syncNotice, setSyncNotice] = useState<string | null>(null);

  const loadLive = useCallback(async () => {
    const [ex, ev] = await Promise.all([apiFetch("/api/dashboard/executive"), apiFetch("/api/events")]);
    setExec(ex);
    setEvents(ev.events || []);
  }, []);

  useEffect(() => {
    loadLive();
    let ws: WebSocket | null = null;
    try {
      ws = new WebSocket(WS_URL);
      ws.onopen = () => setWsConnected(true);
      ws.onclose = () => setWsConnected(false);
    } catch {
      setWsConnected(false);
    }
    return () => {
      if (ws) ws.close();
    };
  }, [loadLive]);

  const advanceClock = async (slot: number) => {
    await apiFetch("/api/festivals/1/environment", {
      method: "PATCH",
      body: JSON.stringify({ current_clock_slot: slot }),
    });
    await loadLive();
  };

  const handleOfflineTest = async () => {
    const msg = await triggerSafeOfflineSync();
    setSyncNotice(msg);
  };

  const currSlot = exec?.festival?.current_clock_slot ?? 12;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <Radio className="w-5 h-5 text-emerald-400" /> Live Operations Center &amp; Offline Resilience Hub
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Real-time festival clock control, active stage run-sheet, WebSocket link, and conflict-safe offline cache synchronization.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span
            className={`px-3 py-1.5 rounded-full text-xs font-mono border flex items-center gap-1.5 ${
              wsConnected
                ? "bg-emerald-500/15 border-emerald-500/30 text-emerald-300"
                : "bg-slate-800 border-slate-700 text-slate-400"
            }`}
          >
            <Wifi className="w-3.5 h-3.5" /> WebSocket: {wsConnected ? "LIVE" : "HTTP POLL"}
          </span>
          <button
            onClick={handleOfflineTest}
            className="px-3 py-1.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-xs font-bold text-white flex items-center gap-1.5"
          >
            <RefreshCw className="w-3.5 h-3.5" /> Run Safe Reconnect Sync Check
          </button>
        </div>
      </div>

      {syncNotice && (
        <div className="p-3 rounded-xl bg-emerald-950/60 border border-emerald-500/40 text-xs text-emerald-200">
          {syncNotice}
        </div>
      )}

      {/* Operational Clock Slider */}
      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2 text-xs">
        <div className="flex items-center justify-between">
          <span className="font-bold text-white">
            Festival Operational Clock: Slot {currSlot} / 83 (Day {Math.floor(currSlot / 28) + 1})
          </span>
          <div className="flex gap-2">
            {[12, 18, 32, 62].map((sl) => (
              <button
                key={sl}
                onClick={() => advanceClock(sl)}
                className={`px-2.5 py-1 rounded border ${
                  currSlot === sl ? "bg-blue-600 border-blue-400 text-white" : "bg-slate-950 border-slate-800 text-slate-300"
                }`}
              >
                Jump Slot {sl}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Live Run-Sheet + Offline Emergency SOP Cache */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-7 p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2.5">
          <h2 className="text-sm font-bold text-white">Active &amp; Upcoming Master Run-Sheet</h2>
          <div className="space-y-2 max-h-96 overflow-y-auto text-xs">
            {events
              .filter((e) => e.status !== "Cancelled")
              .map((ev) => (
                <div
                  key={ev.id}
                  className="p-3 rounded-xl bg-slate-950 border border-slate-800 flex items-center justify-between"
                >
                  <div>
                    <span className="font-mono text-cyan-400 mr-2">{ev.code}</span>
                    <strong className="text-white">{ev.name}</strong>
                    <div className="text-[11px] text-slate-400 mt-0.5">
                      {ev.venue_name} • {ev.time_label}
                    </div>
                  </div>
                  <span className="px-2 py-0.5 rounded bg-slate-800 text-[10px] font-bold">{ev.status}</span>
                </div>
              ))}
          </div>
        </div>

        <div className="lg:col-span-5 p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-3 text-xs">
          <h2 className="text-sm font-bold text-white flex items-center gap-1.5">
            <ShieldCheck className="w-4 h-4 text-emerald-400" /> Offline Resilience Cached Emergency SOPs
          </h2>
          <p className="text-slate-400 text-[11px]">
            Locally cached in browser storage (Schedule v{offlineBundle?.schedule_version || 1}). Never overwrites newer server versions upon reconnection.
          </p>
          <div className="space-y-2">
            {(offlineBundle?.approved_emergency_procedures || []).map((sop: any) => (
              <div key={sop.code} className="p-3 rounded-xl bg-slate-950 border border-slate-800 space-y-1">
                <div className="font-mono text-amber-300 font-bold">{sop.code} — {sop.title}</div>
                <div className="text-cyan-300">{sop.contact}</div>
                <div className="text-slate-400 text-[11px]">{sop.note}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}