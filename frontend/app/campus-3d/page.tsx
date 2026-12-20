"use client";

import React, { useCallback, useEffect, useState } from "react";
import dynamic from "next/dynamic";
import { ArrowRight, Box, Camera, Layers, Map as MapIcon, Sparkles } from "lucide-react";
import FallbackMap2D from "@/digital-twin/FallbackMap2D";
import { usePlanner } from "@/hooks/usePlanner";
import { apiFetch, formatINR } from "@/services/api";

const CampusTwin3D = dynamic(() => import("@/digital-twin/CampusTwin3D"), {
  ssr: false,
  loading: () => (
    <div className="w-full h-full flex items-center justify-center bg-slate-900 text-xs font-mono text-cyan-300">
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
      {/* Jewel Royal-Indigo Header */}
      <section className="hero-jewel rounded-3xl p-5 sm:p-6 text-white flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="text-[11px] font-mono font-bold uppercase tracking-wider text-cyan-200 flex items-center gap-1.5">
            <Box className="w-3.5 h-3.5" /> INTERACTIVE 3D ARCHITECTURAL CAMPUS &amp; RELOCATION GRAPHIC
          </div>
          <h1 className="text-2xl font-extrabold text-white mt-0.5">
            10-Venue Spatial Twin &amp; Event Relocation Arcs
          </h1>
          <p className="text-xs text-indigo-100/90 mt-1">
            Live-wired to CP-SAT Schedule v{twinData?.viewing_schedule_version || state?.festival?.schedule_version || 1}. Closed rooms render lockdown beacons; relocated events project 3D parabolic arcs to replacement rooms.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 text-xs">
          {(state?.pipeline_steps || []).length > 1 && (
            <select
              aria-label="Select Schedule Version"
              value={activeVersion || ""}
              onChange={(e) => setSelectedStepVersion(Number(e.target.value))}
              className="bg-white text-indigo-950 font-bold rounded-xl px-3 py-2 text-xs font-mono shadow-sm"
            >
              {(state?.pipeline_steps || []).map((st: any) => (
                <option key={st.version} value={st.version}>
                  v{st.version} — {st.update_applied?.title || st.label}
                </option>
              ))}
            </select>
          )}

          {!mode2D && (
            <div className="flex items-center gap-1 p-1 rounded-xl bg-white/15 border border-white/25 backdrop-blur-md">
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
                  className={`px-2.5 py-1 rounded-lg font-bold flex items-center gap-1 ${
                    cameraMode === cm ? "bg-white text-indigo-950 shadow-sm" : "text-indigo-100 hover:text-white"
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
            className={`px-3 py-2 rounded-xl border font-bold flex items-center gap-1.5 ${
              showHeatmap ? "bg-amber-300 border-amber-200 text-slate-950" : "bg-white/15 border-white/25 text-white"
            }`}
          >
            <Layers className="w-3.5 h-3.5" /> Capacity Rings
          </button>

          <button
            type="button"
            onClick={() => setMode2D(!mode2D)}
            className="px-3.5 py-2 rounded-xl bg-white hover:bg-indigo-50 font-extrabold text-indigo-950 flex items-center gap-1.5 shadow-sm"
          >
            <MapIcon className="w-3.5 h-3.5 text-indigo-600" /> {mode2D ? "Switch to 3D Campus" : "2D Schematic Map"}
          </button>
        </div>
      </section>

      {/* Crisp White 10-Room Selector Pills */}
      <div className="flex items-center gap-2.5 overflow-x-auto pb-1">
        {venues.map((v) => {
          const isClosed = v.status !== "open";
          const isSel = v.id === activeVenue?.id;
          return (
            <button
              key={v.code}
              type="button"
              onClick={() => focusRoom(v)}
              className={`shrink-0 px-3.5 py-2.5 rounded-2xl border text-left text-xs transition-all tabular-nums ${
                isSel
                  ? "bg-indigo-600 border-indigo-600 text-white shadow-lg shadow-indigo-600/25"
                  : isClosed
                  ? "bg-rose-50 border-rose-300 text-rose-900"
                  : "surface-card text-slate-800 hover:border-indigo-400"
              }`}
            >
              <div className="flex items-center gap-2">
                <span className={`font-mono font-extrabold ${isSel ? "text-cyan-200" : isClosed ? "text-rose-700" : "text-indigo-700"}`}>
                  {v.code}
                </span>
                <span className={`font-mono text-[10px] font-bold px-1.5 py-0.5 rounded ${isSel ? "bg-white/20 text-white" : "bg-slate-100 text-slate-700"}`}>
                  {v.capacity} seats
                </span>
                {isClosed && <span className="text-[10px] font-extrabold text-rose-600 uppercase">CLOSED</span>}
              </div>
              <div className={`text-[11px] font-semibold truncate max-w-[155px] mt-0.5 ${isSel ? "text-white" : "text-slate-600"}`}>
                {v.name}
              </div>
            </button>
          );
        })}
      </div>

      {/* Main 3D Viewport + Pure White Room & Relocation Inspector */}
      <section className="grid grid-cols-1 xl:grid-cols-12 gap-5">
        <div className="xl:col-span-8 h-[560px] rounded-3xl overflow-hidden surface-panel p-2 relative">
          <div className="w-full h-full rounded-2xl overflow-hidden">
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
              <div className="w-full h-full flex items-center justify-center bg-slate-100 text-xs font-mono text-slate-500">
                Loading 10-Venue Spatial State...
              </div>
            )}
          </div>
        </div>

        <div className="xl:col-span-4 space-y-4">
          {activeVenue && (
            <div className="surface-panel rounded-3xl p-5 space-y-3.5 text-xs border-t-4 border-t-indigo-600">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <span className="font-mono font-extrabold text-indigo-700">
                    {activeVenue.code} · {activeVenue.zone}
                  </span>
                  <h2 className="text-lg font-extrabold text-slate-900 mt-0.5">{activeVenue.name}</h2>
                </div>
                <span
                  className={`px-2.5 py-1 rounded-full text-[10px] font-mono font-extrabold uppercase border ${
                    activeVenue.status === "open"
                      ? "bg-emerald-100 text-emerald-800 border-emerald-300"
                      : "bg-rose-100 text-rose-800 border-rose-300"
                  }`}
                >
                  {activeVenue.status}
                </span>
              </div>

              <div className="grid grid-cols-2 gap-2.5 p-3.5 rounded-2xl surface-well tabular-nums">
                <div>
                  <div className="text-[10px] font-bold text-slate-500 uppercase">Room Capacity</div>
                  <div className="text-base font-extrabold text-slate-900 mt-0.5">{activeVenue.capacity} seats</div>
                </div>
                <div>
                  <div className="text-[10px] font-bold text-slate-500 uppercase">Operating Cost</div>
                  <div className="text-base font-extrabold text-indigo-700 mt-0.5">
                    {formatINR(activePlannerVenue?.operating_cost_inr ?? 2000)}
                  </div>
                </div>
                <div>
                  <div className="text-[10px] font-bold text-slate-500 uppercase">Scheduled Events</div>
                  <div className="text-base font-extrabold text-slate-900 mt-0.5">{activeVenue.events?.length || 0}</div>
                </div>
                <div>
                  <div className="text-[10px] font-bold text-slate-500 uppercase">Assigned Shifts</div>
                  <div className="text-base font-extrabold text-emerald-700 mt-0.5">
                    {activeVenue.volunteer_shifts_assigned || 0} vols
                  </div>
                </div>
              </div>

              <div className="space-y-2 max-h-52 overflow-y-auto pr-1">
                <div className="text-[11px] font-bold text-slate-700">Events Assigned to {activeVenue.code}</div>
                {(activeVenue.events || []).length === 0 ? (
                  <div className="p-3 rounded-xl surface-well text-slate-500">
                    No active events in this room.
                  </div>
                ) : (
                  (activeVenue.events || []).map((ev: any) => (
                    <div key={ev.code} className="p-3 rounded-xl surface-well flex items-center justify-between gap-2">
                      <div className="min-w-0">
                        <div className="font-mono font-extrabold text-indigo-700">
                          {ev.code} <span className="text-slate-500 font-normal">· {ev.expected_attendees}p</span>
                        </div>
                        <div className="text-slate-900 font-bold truncate">{ev.name}</div>
                        <div className="text-[10px] font-mono text-slate-500">{ev.time_label}</div>
                      </div>
                      <span className="px-2 py-0.5 rounded bg-emerald-100 border border-emerald-300 font-mono font-bold text-[10px] text-emerald-800 shrink-0">
                        {ev.status}
                      </span>
                    </div>
                  ))
                )}
              </div>
            </div>
          )}

          {/* Active 3D Relocation Arcs */}
          <div className="surface-panel rounded-3xl p-5 space-y-3 text-xs border-t-4 border-t-amber-500">
            <h3 className="text-sm font-extrabold text-slate-900 flex items-center gap-1.5">
              <Sparkles className="w-4 h-4 text-amber-500" /> 3D Event Relocation Arcs ({movements.length})
            </h3>
            {movements.length === 0 ? (
              <p className="text-slate-600 text-[11px]">
                No room relocations yet in v{activeVersion || 1}. Trigger &ldquo;Two Venues Close&rdquo; or &ldquo;Demo Case&rdquo; in Pipeline Studio to visualize 3D arcs.
              </p>
            ) : (
              <div className="space-y-2 max-h-56 overflow-y-auto pr-1">
                {movements.map((m: any) => (
                  <div key={m.event_code} className="p-3 rounded-xl bg-amber-50/80 border border-amber-200 space-y-1">
                    <div className="font-mono font-extrabold text-slate-900">{m.event_code} · {m.event_name}</div>
                    <div className="flex items-center gap-1.5 font-mono text-[11px]">
                      <span className="text-rose-700 font-bold">{m.from_venue_code}</span>
                      <ArrowRight className="w-3 h-3 text-indigo-600" />
                      <span className="text-emerald-700 font-extrabold">{m.to_venue_code}</span>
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
