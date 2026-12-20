"use client";

import React, { useCallback, useEffect, useState } from "react";
import { QRCodeSVG } from "qrcode.react";
import { CheckCircle2, Plus, QrCode } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function RegistrationCheckInPage() {
  const [regs, setRegs] = useState<any[]>([]);
  const [events, setEvents] = useState<any[]>([]);
  const [selectedReg, setSelectedReg] = useState<any>(null);
  const [scanToken, setScanToken] = useState("");
  const [newName, setNewName] = useState("Synthetic Student Delegate");
  const [newEventId, setNewEventId] = useState<number>(6);
  const [reqAcc, setReqAcc] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);

  const loadRegs = useCallback(async () => {
    const [rList, evRes] = await Promise.all([apiFetch("/api/registrations"), apiFetch("/api/events")]);
    setRegs(rList);
    setEvents(evRes.events || []);
    if (rList.length && !selectedReg) {
      const unchk = rList.find((x: any) => x.status !== "checked_in") || rList[0];
      setSelectedReg(unchk);
      setScanToken(unchk.qr_token);
    }
  }, [selectedReg]);

  useEffect(() => {
    loadRegs();
  }, [loadRegs]);

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await apiFetch("/api/registrations", {
        method: "POST",
        body: JSON.stringify({ event_id: newEventId, attendee_name: newName, requires_accessibility: reqAcc }),
      });
      setScanToken(res.qr_token);
      setMsg(`Registered synthetic attendee ${res.attendee_code} — QR Token ${res.qr_token} ready to scan!`);
      await loadRegs();
    } catch (err: any) {
      setMsg(err.message);
    }
  };

  const handleScanCheckIn = async () => {
    try {
      const res = await apiFetch("/api/registrations/qr-checkin", {
        method: "POST",
        body: JSON.stringify({ qr_token: scanToken }),
      });
      setMsg(`QR Check-In Verified: ${res.attendee_name} (${res.attendee_code}) admitted to ${res.event_code}!`);
      await loadRegs();
    } catch (err: any) {
      setMsg(err.message);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-xl font-bold text-white flex items-center gap-2">
          <QrCode className="w-5 h-5 text-cyan-400" /> Registration &amp; QR Gate Check-In (Synthetic Demo Cohort)
        </h1>
        <p className="text-xs text-slate-400 mt-0.5">
          Generates real scannable QR tokens, enforces venue safe-capacity ceilings and duplicate-scan prevention, and updates Crowd Intelligence live.
        </p>
      </div>

      {msg && (
        <div className="p-3 rounded-xl bg-blue-950/60 border border-blue-500/40 text-xs text-cyan-200">{msg}</div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 text-xs">
        {/* Register Synthetic Attendee + Gate QR Scanner */}
        <div className="lg:col-span-5 space-y-4">
          <form onSubmit={handleRegister} className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-3">
            <h2 className="text-sm font-bold text-white">1. Register Synthetic Attendee &amp; Issue QR Pass</h2>
            <input
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              placeholder="Attendee Name"
              className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-white"
              required
            />
            <select
              value={newEventId}
              onChange={(e) => setNewEventId(Number(e.target.value))}
              className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-white"
            >
              {events.map((ev) => (
                <option key={ev.id} value={ev.id}>
                  {ev.code} — {ev.name}
                </option>
              ))}
            </select>
            <label className="flex items-center gap-2 text-slate-300">
              <input type="checkbox" checked={reqAcc} onChange={(e) => setReqAcc(e.target.checked)} />
              Requires Wheelchair / Assistive Accommodation
            </label>
            <button type="submit" className="w-full py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-bold flex items-center justify-center gap-1.5">
              <Plus className="w-4 h-4" /> Issue Synthetic QR Registration
            </button>
          </form>

          <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-3">
            <h2 className="text-sm font-bold text-white">2. Gate QR Check-In Verification Terminal</h2>
            {scanToken && (
              <div className="p-3 bg-white rounded-xl w-fit mx-auto">
                <QRCodeSVG value={scanToken} size={132} />
              </div>
            )}
            <input
              value={scanToken}
              onChange={(e) => setScanToken(e.target.value)}
              placeholder="Scan or paste QR token..."
              className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 font-mono text-cyan-300"
            />
            <button
              type="button"
              onClick={handleScanCheckIn}
              className="w-full py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold flex items-center justify-center gap-1.5"
            >
              <CheckCircle2 className="w-4 h-4" /> Verify QR &amp; Admit Attendee
            </button>
          </div>
        </div>

        {/* Attendee Roster */}
        <div className="lg:col-span-7 p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2.5">
          <h2 className="text-sm font-bold text-white">Synthetic Registration Roster (Click Any Row to Load QR)</h2>
          <div className="space-y-2 max-h-[460px] overflow-y-auto">
            {regs.map((r) => (
              <div
                key={r.id}
                onClick={() => {
                  setSelectedReg(r);
                  setScanToken(r.qr_token);
                }}
                className="cursor-pointer p-3 rounded-xl bg-slate-950 border border-slate-800 hover:border-cyan-400 flex items-center justify-between"
              >
                <div>
                  <div className="font-semibold text-white">
                    <span className="font-mono text-cyan-400 mr-2">{r.attendee_code}</span>
                    {r.attendee_name}
                  </div>
                  <div className="text-[11px] text-slate-400">
                    {r.event_label} • <span className="font-mono">{r.qr_token}</span>
                  </div>
                </div>
                <span
                  className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${
                    r.status === "checked_in" ? "bg-emerald-500/20 text-emerald-300" : "bg-amber-500/20 text-amber-300"
                  }`}
                >
                  {r.status}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}