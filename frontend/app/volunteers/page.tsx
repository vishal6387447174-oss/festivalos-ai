"use client";

import React, { useCallback, useEffect, useState } from "react";
import { ShieldCheck, Users } from "lucide-react";
import { apiFetch } from "@/services/api";

export default function VolunteerManagementPage() {
  const [vols, setVols] = useState<any[]>([]);
  const [skillFilter, setSkillFilter] = useState("ALL");
  const [msg, setMsg] = useState<string | null>(null);

  const loadVols = useCallback(async () => {
    const res = await apiFetch("/api/volunteers");
    setVols(res);
  }, []);

  useEffect(() => {
    loadVols();
  }, [loadVols]);

  const toggleAvail = async (id: number) => {
    try {
      await apiFetch(`/api/volunteers/${id}/toggle-availability`, { method: "PATCH" });
      await loadVols();
    } catch (e: any) {
      setMsg(e.message);
    }
  };

  const skills = [
    "ALL",
    "Audio/AV",
    "Stage Management",
    "Crowd Control",
    "Tech Support",
    "Medical/First Aid",
    "Accessibility Support",
    "Hospitality",
    "Security",
  ];

  const filtered = vols.filter(
    (v) => skillFilter === "ALL" || (v.skills || []).includes(skillFilter)
  );

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <Users className="w-5 h-5 text-teal-400" /> Volunteer &amp; Workforce Management ({vols.length} Volunteers)
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Skill-based shift allocation (HC-03, HC-05, HC-06), 12-hour rest cap enforcement, replacement suggestions, and RBAC PII masking.
          </p>
        </div>
        <div className="flex items-center gap-1.5 text-xs px-3 py-1.5 rounded-full bg-emerald-500/15 border border-emerald-500/30 text-emerald-300">
          <ShieldCheck className="w-3.5 h-3.5" /> Personal Contact PII Redacted Unless Admin
        </div>
      </div>

      {msg && (
        <div className="p-3 rounded-xl bg-amber-950/60 border border-amber-500/40 text-xs text-amber-200">{msg}</div>
      )}

      <div className="flex flex-wrap gap-1.5 text-xs">
        {skills.map((sk) => (
          <button
            key={sk}
            onClick={() => setSkillFilter(sk)}
            className={`px-2.5 py-1 rounded-md border ${
              skillFilter === sk
                ? "bg-teal-500/20 border-teal-400 text-teal-200 font-semibold"
                : "bg-slate-900 border-slate-800 text-slate-400"
            }`}
          >
            {sk}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3 text-xs">
        {filtered.map((v) => (
          <div key={v.id} className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2.5">
            <div className="flex items-center justify-between">
              <div>
                <span className="font-mono text-cyan-400 font-bold">{v.code}</span>
                <span className="text-slate-400 ml-2">• {v.department}</span>
                <h3 className="text-sm font-bold text-white">{v.name}</h3>
              </div>
              <button
                onClick={() => toggleAvail(v.id)}
                className={`px-2.5 py-1 rounded-lg font-bold text-[10px] uppercase ${
                  v.is_available
                    ? "bg-emerald-500/20 text-emerald-300 border border-emerald-500/30"
                    : "bg-red-500/20 text-red-300 border border-red-500/30"
                }`}
              >
                {v.is_available ? "Available" : "Absent"}
              </button>
            </div>

            <div className="text-[11px] text-slate-400 flex justify-between">
              <span>Contact: <span className="font-mono text-slate-300">{v.contact_display}</span></span>
              <span>Workload: <strong>{v.workload_hours}h / {v.max_rest_compliant_hours}h</strong></span>
            </div>

            <div className="flex flex-wrap gap-1">
              {(v.skills || []).map((sk: string) => (
                <span key={sk} className="px-2 py-0.5 rounded bg-slate-800 text-cyan-300 text-[10px]">
                  {sk}
                </span>
              ))}
            </div>

            <div className="text-[11px] text-slate-400">
              Assigned Shifts ({v.assigned_shifts?.length || 0}):{" "}
              {(v.assigned_shifts || []).map((s: any) => s.event_code).join(", ") || "Standby Reserve"}
            </div>

            {!v.is_available && v.replacement_suggestions?.length > 0 && (
              <div className="p-2 rounded-lg bg-amber-950/40 border border-amber-500/30 text-[11px] text-amber-200">
                Skill-Matched Replacements: <strong>{v.replacement_suggestions.join(", ")}</strong>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}