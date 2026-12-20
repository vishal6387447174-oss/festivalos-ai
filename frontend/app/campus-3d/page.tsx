"use client";

import React, { useCallback, useEffect, useState } from "react";
import dynamic from "next/dynamic";
import { ArrowRight, Box, Building2, Camera, Layers, Map as MapIcon, Sparkles } from "lucide-react";
import FallbackMap2D from "@/digital-twin/FallbackMap2D";
import { usePlanner } from "@/hooks/usePlanner";
import { apiFetch, formatINR } from "@/services/api";

const CampusTwin3D = dynamic(() => import("@/digital-twin/CampusTwin3D"), {
  ssr: false,
  loading: () => (
    <div className="w-full h-full flex items-center justify-center bg-[#050b19] text-xs font-mono text-cyan-300">
      Initializing Three.js Architectural Campus Engine...
    </div>
  ),
});

export default function Campus3DGraphicPage() {
  const { state, selectedStepVersion, setSelectedStepVersion } = usePlanner();
  const [twinData, setTwinData] = useState<any>(null);
  const [mode2D, setMode2D] = useState<boolean>(false);
  const [selectedVenueId, setSelectedVenueId] = useState<number | null>(null);
  const [showHeatmap, setShowHeatmap] = useState<boolean>(true);
  const [cameraMode, setCameraMode] = useState<"aerial" | "first_person" | "venue" | "stage">("aerial");
  const [cameraTarget, setCameraTarget] = useState<any>(null);

  const activeVersion = selectedStepVersion ?? state?.festival?.schedule_version ?? undefined;

  const loadTwin = useCallback(async () => {
    try {
      const q = activeVersion ? `?schedule_version=${activeVersion}` : "";
      const res = await apiFetch(`/api/digital-twin/state${q}`);
      setTwinData(res);
      if (!selectedVenueId && res?.venues?.length) {
        const wsRoom = res.venues.find((v: any) => v.code === "VEN-09") || res.venues[0];
        setSelectedVenueId(wsRoom.id);
      }
    } catch {
      // ignore
    }
  }, [activeVersion, selectedVenueId]);

  useEffect(() => {
    loadTwin();
  }, [loadTwin, state?.festival?.schedule_version]);

  const venues: any[] = twinData?.venues || [];
  const movements: any[] = twinData?.event_movements || [];
  const activeVenue = venues.find((v) => v.id === selectedVenueId) || venues[0] || null;
  const plannerVenues: any[] = state?.venues || [];
  const activePlannerVenue = plannerVenues.find((pv) => pv.code === activeVenue?.code);

  const focusRoom = (v: any) => {
    setSelectedVenueId(v.id);
    if (v.position) {
      setCameraMode("venue");
      setCameraTarget({
        position: [v.position[0] + 22, 18, v.position[2] + 24],
        target: [v.position[0], 3, v.position[2]],
        mode: "venue",
      });
    }
  };

  return (
    <div className="space-y-5">
      {/* Header & Controls */}
      <section className="glass-panel rounded-3xl p-5 flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="text-[11px] font-mono uppercase tracking-wider text-cyan-300 flex items-center gap-1.5">
            <Box className="w-3.5 h-3.5" /> INTERACTIVE 3D ARCHITECTURAL CAMPUS &amp; RELOCATION GRAPHIC
          </div>
          <h1 className="text-2xl font-extrabold text-white mt-0.5">
            10-Venue Spatial Twin &amp; Event Relocation Arcs
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Live-wired to CP-SAT Schedule v{twinData?.viewing_schedule_version || state?.festival?.schedule_version || 1}. Closed rooms render lockdown beacons; relocated events project 3D parabolic arcs to replacement rooms.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 text-xs">
          {/* Version Selector */}
          {(state?.pipeline_steps || []).length > 1 && (
            <select
              aria-label="Select Schedule Version"
              value={activeVersion || ""}
              onChange={(e) => setSelectedStepVersion(Number(e.target.value))}
              className="bg-slate-950 border border-cyan-400/35 rounded-xl px-3 py-2 text-xs font-mono text-cyan-200"
            >
              {(state?.pipeline_steps || []).map((st: any) => (
                <option key={st.version} value={st.version}>
                  v{st.version} — {st.update_applied?.title || st.label}
                </option>
              ))}
            </select>
          )}

          {/* Camera Presets */}
          {!mode2D && (
            <div className="flex items-center gap-1 p-1 rounded-xl bg-slate-950/90 border border-white/[0.08]">
              {(
                [
                  ["aerial", "Aerial"],
                  ["stage", "Main Stage"],
                  ["first_person", "Walk (WASD)"],
                ] as const
              ).map(([cm, lbl]) => (
                <button
                  key={cm}
                  type="button"
                  onClick={() => {
                    setCameraMode(cm);
                    if (cm === "aerial") setCameraTarget({ position: [0, 82, 92], target: [0, 0, -6], mode: "aerial" });
                  }}
                  className={`px-2.5 py-1 rounded-lg font-semibold flex items-center gap-1 ${
                    cameraMode === cm ? "bg-cyan-500/20 text-cyan-200 border border-cyan-400/30" : "text-slate-400 hover:text-white"
                  }`}
                >
                  <Camera className="w-3 h-3" /> {lbl}
                </button>
              ))}
            </div>
          )}

          <button
            type="button"
            onClick={() => setShowHeatmap(!showHeatmap)}
            className={`px-3 py-2 rounded-xl border font-semibold flex items-center gap-1.5 ${
              showHeatmap ? "bg-violet-500/20 border-violet-400/40 text-violet-200" : "bg-slate-950 border-white/[0.08] text-slate-400"
            }`}
          >
            <Layers className="w-3.5 h-3.5" /> Capacity Rings
          </button>

          <button
            type="button"
            onClick={() => setMode2D(!mode2D)}
            className="px-3.5 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 border border-white/[0.12] font-semibold text-cyan-200 flex items-center gap-1.5"
          >
            <MapIcon className="w-3.5 h-3.5" /> {mode2D ? "Switch to 3D Campus" : "2D Schematic Map"}
          </button>
        </div>
      </section>

      {/* Quick 10-Room Capacity & Status Pill Strip */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1">
        {venues.map((v) => {
          const isClosed = v.status !== "open";
          const isSel = v.id === activeVenue?.id;
          return (
            <button
              key={v.code}
              type="button"
              onClick={() => focusRoom(v)}
              className={`shrink-0 px-3 py-2 rounded-2xl border text-left text-xs transition-all tabular-nums ${
                isSel
                  ? "bg-cyan-500/20 border-cyan-400 text-white shadow-lg shadow-cyan-500/10"
                  : isClosed
                  ? "bg-rose-950/30 border-rose-500/40 text-rose-200"
                  : "glass-card text-slate-300 hover:border-white/[0.18]"
              }`}
            >
              <div className="flex items-center gap-2">
                <span className="font-mono font-bold text-cyan-300">{v.code}</span>
                <span className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-slate-900/90">
                  {v.capacity} seats
                </span>
                {isClosed && <span className="text-[10px] font-bold text-rose-400 uppercase">CLOSED</span>}
              </div>
              <div className="text-[11px] truncate max-w-[155px] mt-0.5">{v.name}</div>
            </button>
          );
        })}
      </div>

      {/* Main 3D Viewport + Room & Relocation Arc Inspector */}
      <section className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        <div className="xl:col-span-8 h-[560px] rounded-3xl overflow-hidden glass-panel relative">
          {twinData ? (
            mode2D ? (
              <FallbackMap2D
                data={twinData}
                selectedVenueId={activeVenue?.id ?? null}
                onSelectVenue={(v: any) => focusRoom(v)}
                showAccessibilityRoutes={false}
                showTransportRoutes={false}
              />
            ) : (
              <CampusTwin3D
                data={twinData}
                selectedVenueId={activeVenue?.id ?? null}
                onSelectVenue={(v) => focusRoom(v)}
                categoryFilter="ALL"
                showHeatmap={showHeatmap}
                showAccessibilityRoutes={false}
                showTransportRoutes={false}
                cameraTarget={cameraTarget}
                cameraMode={cameraMode}
                crowdDisplayMode="individuals"
                graphicsQuality="high"
              />
            )
          ) : (
            <div className="w-full h-full flex items-center justify-center text-xs font-mono text-slate-400">
              Loading 10-Venue Spatial State...
            </div>
          )}
        </div>

        {/* Right Column: Room Details & Active Relocation Arcs */}
        <div className="xl:col-span-4 space-y-4">
          {activeVenue && (
            <div className="glass-panel rounded-3xl p-5 space-y-3.5 text-xs">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <span className="font-mono font-bold text-cyan-300">
                    {activeVenue.code} · {activeVenue.zone}
                  </span>
                  <h2 className="text-lg font-extrabold text-white mt-0.5">{activeVenue.name}</h2>
                </div>
                <span
                  className={`px-2.5 py-1 rounded-full text-[10px] font-mono font-bold uppercase border ${
                    activeVenue.status === "open"
                      ? "bg-emerald-500/15 text-emerald-300 border-emerald-400/35"
                      : "bg-rose-500/20 text-rose-300 border-rose-400/35"
                  }`}
                >
                  {activeVenue.status}
                </span>
              </div>

              <div className="grid grid-cols-2 gap-2.5 p-3.5 rounded-2xl bg-slate-950/80 border border-white/[0.07] tabular-nums">
                <div>
                  <div className="text-[10px] text-slate-400 uppercase">Room Capacity</div>
                  <div className="text-base font-extrabold text-white mt-0.5">{activeVenue.capacity} seats</div>
                </div>
                <div>
                  <div className="text-[10px] text-slate-400 uppercase">Operating Cost</div>
                  <div className="text-base font-extrabold text-cyan-300 mt-0.5">
                    {formatINR(activePlannerVenue?.operating_cost_inr ?? 2000)}
                  </div>
                </div>
                <div>
                  <div className="text-[10px] text-slate-400 uppercase">Scheduled Events</div>
                  <div className="text-base font-extrabold text-white mt-0.5">{activeVenue.events?.length || 0}</div>
                </div>
                <div>
                  <div className="text-[10px] text-slate-400 uppercase">Assigned Shifts</div>
                  <div className="text-base font-extrabold text-emerald-300 mt-0.5">
                    {activeVenue.volunteer_shifts_assigned || 0} vols
                  </div>
                </div>
              </div>

              <div className="space-y-2 max-h-52 overflow-y-auto pr-1">
                <div className="text-[11px] font-semibold text-slate-300">Events Assigned to {activeVenue.code}</div>
                {(activeVenue.events || []).length === 0 ? (
                  <div className="p-3 rounded-xl bg-slate-950/60 border border-white/[0.05] text-slate-400">
                    No active events in this room.
                  </div>
                ) : (
                  (activeVenue.events || []).map((ev: any) => (
                    <div key={ev.code} className="p-2.5 rounded-xl bg-slate-950/80 border border-white/[0.07] flex items-center justify-between gap-2">
                      <div className="min-w-0">
                        <div className="font-mono font-bold text-cyan-300">
                          {ev.code} <span className="text-slate-400 font-normal">· {ev.expected_attendees}p</span>
                        </div>
                        <div className="text-white font-semibold truncate">{ev.name}</div>
                        <div className="text-[10px] font-mono text-slate-400">{ev.time_label}</div>
                      </div>
                      <span className="px-2 py-0.5 rounded bg-slate-900 font-mono text-[10px] text-emerald-300 shrink-0">
                        {ev.status}
                      </span>
                    </div>
                  ))
                )}
              </div>
            </div>
          )}

          {/* Active 3D Relocation Arcs List */}
          <div className="glass-panel rounded-3xl p-5 space-y-3 text-xs">
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-bold text-white flex items-center gap-1.5">
                <Sparkles className="w-4 h-4 text-amber-400" /> 3D Event Relocation Arcs ({movements.length})
              </h3>
            </div>
            {movements.length === 0 ? (
              <p className="text-slate-400 text-[11px]">
                No room relocations yet in v{activeVersion || 1}. Trigger &ldquo;Two Venues Close&rdquo; or &ldquo;Demo Case&rdquo; in Pipeline Studio to visualize 3D arcs.
              </p>
            ) : (
              <div className="space-y-2 max-h-56 overflow-y-auto pr-1">
                {movements.map((m: any) => (
                  <div key={m.event_code} className="p-2.5 rounded-xl bg-slate-950/80 border border-amber-400/25 space-y-1">
                    <div className="font-mono font-bold text-amber-200">{m.event_code} · {m.event_name}</div>
                    <div className="flex items-center gap-1.5 font-mono text-[11px] text-slate-300">
                      <span className="text-rose-300">{m.from_venue_code}</span>
                      <ArrowRight className="w-3 h-3 text-amber-400" />
                      <span className="text-emerald-300 font-bold">{m.to_venue_code}</span>
                      <span className="text-slate-500 ml-auto">{m.time_label}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </section>
    </div>
  );
}
