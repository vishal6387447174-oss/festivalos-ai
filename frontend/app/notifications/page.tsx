"use client";

import React, { useCallback, useEffect, useState } from "react";
import { Bell, CheckCheck } from "lucide-react";
import { apiFetch } from "@/services/api";
import { useApp } from "@/hooks/useAuth";

export default function NotificationsPage() {
  const { refreshGlobalMeta } = useApp();
  const [notifs, setNotifs] = useState<any[]>([]);

  const loadNotifs = useCallback(async () => {
    const res = await apiFetch("/api/notifications");
    setNotifs(res);
  }, []);

  useEffect(() => {
    loadNotifs();
  }, [loadNotifs]);

  const markAll = async () => {
    await apiFetch("/api/notifications/mark-all-read", { method: "POST" });
    await loadNotifs();
    await refreshGlobalMeta();
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <Bell className="w-5 h-5 text-cyan-400" /> Smart Notification Center (Approval-Gated Dispatch)
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            In-App, Email, and SMS provider adapters. Consequential schedule/venue broadcasts remain HELD until human Organizer approval commits.
          </p>
        </div>
        <button
          onClick={markAll}
          className="px-3.5 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 border border-slate-700 text-xs font-semibold text-slate-200 flex items-center gap-1.5"
        >
          <CheckCheck className="w-4 h-4 text-emerald-400" /> Mark All Read
        </button>
      </div>

      <div className="space-y-2.5 text-xs">
        {notifs.map((n) => (
          <div
            key={n.id}
            className={`p-4 rounded-2xl border flex flex-wrap items-start justify-between gap-3 ${
              n.delivery_status === "held_pending_approval"
                ? "bg-amber-950/35 border-amber-500/40"
                : "bg-slate-900/80 border-slate-800"
            }`}
          >
            <div className="space-y-1">
              <div className="flex items-center gap-2">
                <span className="px-2 py-0.5 rounded bg-slate-800 font-mono uppercase text-[10px] text-cyan-300">
                  {n.channel}
                </span>
                <span className="text-slate-400">→ {n.recipient_group}</span>
                <strong className="text-white text-sm">{n.title}</strong>
              </div>
              <p className="text-slate-300">{n.message}</p>
            </div>
            <span
              className={`px-2.5 py-1 rounded-full font-mono text-[10px] font-bold uppercase ${
                n.delivery_status === "held_pending_approval"
                  ? "bg-amber-500/25 text-amber-200"
                  : "bg-emerald-500/20 text-emerald-300"
              }`}
            >
              {n.delivery_status}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}