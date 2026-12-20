"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import dynamic from "next/dynamic";
import Link from "next/link";
import {
  CloudRain,
  Columns,
  Layers,
  Map,
  Moon,
  Pause,
  Play,
  Radio,
  RefreshCw,
  RotateCcw,
  Search,
  Sun,
  Sunset,
} from "lucide-react";
import { apiFetch, getWsUrl } from "@/services/api";
import { useApp } from "@/hooks/useAuth";
import FallbackMap2D from "@/digital-twin/FallbackMap2D";
import TwinOperationalPanel, { TwinOpMode } from "@/digital-twin/TwinOperationalPanel";

const CampusTwin3D = dynamic(() => import("@/digital-twin/CampusTwin3D"), {
  ssr: false,
  loading: () => (
    <div className="w-full h-full rounded-2xl border border-slate-800 bg-slate-950 flex items-center justify-center text-sm text-cyan-300">
      Initializing Architectural Three.js / React Three Fiber PBR Campus Digital Twin...
    </div>
  ),
});

const OP_MODES: { id: TwinOpMode; label: string }[] = [
  { id: "overview", label: "Overview" },
  { id: "live_ops", label: "Live Ops" },
  { id: "crowd", label: "Crowd" },
  { id: "venue", label: "Venues" },
  { id: "volunteer", label: "Volunteers" },
  { id: "equipment", label: "Equipment" },
  { id: "crisis", label: "Crisis" },
  { id: "ai", label: "AI Network" },
  { id: "recovery", label: "Recovery" },
  { id: "playback", label: "Time Travel" },
];

export default function DigitalTwinPage() {
  const { user, refreshGlobalMeta } = useApp();
  const [data, setData] = useState<any>(null);
  const [baselineData, setBaselineData] = useState<any>(null);
  const [selectedVenue, setSelectedVenue] = useState<any>(null);
  const [selectedEvent, setSelectedEvent] = useState<any>(null);
  const [opMode, setOpMode] = useState<TwinOpMode>("overview");
  const [categoryFilter, setCategoryFilter] = useState<string>("ALL");
  const [showHeatmap, setShowHeatmap] = useState<boolean>(true);
  const [showAccessibility, setShowAccessibility] = useState<boolean>(true);
  const [showTransport, setShowTransport] = useState<boolean>(true);
  const [use2DFallback, setUse2DFallback] = useState<boolean>(false);
  const [splitCompare, setSplitCompare] = useState<boolean>(false);
  const [cameraMode, setCameraMode] = useState<"aerial" | "free" | "first_person" | "third_person" | "venue" | "stage" | "crowd">("aerial");
  const [crowdMode, setCrowdMode] = useState<"individuals" | "density" | "flow">("individuals");
  const [graphicsQuality, setGraphicsQuality] = useState<"low" | "medium" | "high" | "ultra">("high");
  const [cameraPreset, setCameraPreset] = useState<any>(null);
  const [previewPlanId, setPreviewPlanId] = useState<number | null>(null);
  const [selectedVersion, setSelectedVersion] = useState<number | null>(null);
  const [searchText, setSearchText] = useState<string>("");
  const [wsStatus, setWsStatus] = useState<"connected" | "reconnecting" | "offline">("offline");
  const [busy, setBusy] = useState<boolean>(false);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  // Live Operations Simulation Playback Clock (clearly labeled simulated)
  const [simPlaying, setSimPlaying] = useState<boolean>(false);
  const [simSpeed, setSimSpeed] = useState<1 | 2 | 5>(1);
  const [simMinutesOffset, setSimMinutesOffset] = useState<number>(0);

  const lastSeqRef = useRef<number>(0);

  const loadTwin = useCallback(async () => {
    try {
      const q = selectedVersion ? `?schedule_version=${selectedVersion}` : "";
      const res = await apiFetch(`/api/digital-twin/state${q}`);
      setData(res);
      if (res.venues?.length) {
        setSelectedVenue((prev: any) =>
          prev ? res.venues.find((v: any) => v.id === prev.id) || res.venues[0] : res.venues[0]
        );
      }
      if (!res.proposed_recovery_plans?.some((p: any) => p.plan_id === previewPlanId)) {
        setPreviewPlanId(null);
      }
      if (splitCompare) {
        const b = await apiFetch("/api/digital-twin/state?schedule_version=1");
        setBaselineData(b);
      }
    } catch (e: any) {
      setStatusMsg(e.message || "Failed to synchronize Digital Twin state.");
    }
  }, [previewPlanId, selectedVersion, splitCompare]);

  useEffect(() => {
    try {
      const canvas = document.createElement("canvas");
      const gl = canvas.getContext("webgl2") || canvas.getContext("webgl");
      if (!gl) setUse2DFallback(true);
    } catch {
      setUse2DFallback(true);
    }
    loadTwin();
  }, [loadTwin]);

  // Resilient WebSocket /ws/live with exponential reconnect & seq deduplication
  useEffect(() => {
    let ws: WebSocket | null = null;
    let closedByUnmount = false;
    let retryMs = 1500;
    let timer: any = null;

    const connect = () => {
      if (closedByUnmount) return;
      try {
        const wsUrl = getWsUrl();
        ws = new WebSocket(wsUrl);
        ws.onopen = () => {
          setWsStatus("connected");
          retryMs = 1500;
        };
        ws.onclose = () => {
          if (closedByUnmount) return;
          setWsStatus("reconnecting");
          timer = setTimeout(() => {
            retryMs = Math.min(12000, retryMs * 1.6);
            connect();
          }, retryMs);
        };
        ws.onmessage = (evt) => {
          try {
            const msg = JSON.parse(evt.data);
            if (msg.event === "state_updated") {
              const seq = Number(msg.seq || 0);
              if (seq > 0 && seq <= lastSeqRef.current) return; // deduplicate / ignore out-of-order
              if (seq > 0) lastSeqRef.current = seq;
              loadTwin();
            }
          } catch {}
        };
      } catch {
        setWsStatus("offline");
      }
    };
    connect();
    return () => {
      closedByUnmount = true;
      if (timer) clearTimeout(timer);
      if (ws) ws.close();
    };
  }, [loadTwin]);

  // Controlled Simulated Playback Clock (1x / 2x / 5x)
  useEffect(() => {
    if (!simPlaying) return;
    const iv = setInterval(() => {
      setSimMinutesOffset((m) => (m + 5 * simSpeed) % (36 * 60));
    }, 1000);
    return () => clearInterval(iv);
  }, [simPlaying, simSpeed]);

  const updateEnvironment = async (patch: { time_of_day?: string; weather_state?: string }) => {
    try {
      await apiFetch("/api/festivals/1/environment", { method: "PATCH", body: JSON.stringify(patch) });
      await loadTwin();
    } catch (e: any) {
      setStatusMsg(e.message);
    }
  };

  const handleSelectVenue = (v: any) => {
    setSelectedVenue(v);
    setSelectedEvent(null);
    if (cameraMode === "venue" && v?.position) {
      const [x, , z] = v.position;
      setCameraPreset({ position: [x + 22, 22, z + 26], target: [x, 4, z] });
    }
  };

  const focusVenue = (v: any) => {
    if (!v) return;
    setSelectedVenue(v);
    const [x, , z] = v.position;
    setCameraMode("venue");
    setCameraPreset({ position: [x + 22, 22, z + 26], target: [x, 4, z] });
  };

  const handleEntitySearch = (e: React.FormEvent) => {
    e.preventDefault();
    const q = searchText.trim().toLowerCase();
    if (!q || !data) return;
    const vMatch = (data.venues || []).find((v: any) => v.code.toLowerCase().includes(q) || v.name.toLowerCase().includes(q));
    if (vMatch) {
      focusVenue(vMatch);
      setOpMode("venue");
      setStatusMsg(`Focused on Venue ${vMatch.code} (${vMatch.name}).`);
      return;
    }
    for (const v of data.venues || []) {
      const evMatch = (v.events || []).find((ev: any) => ev.code.toLowerCase().includes(q) || ev.name.toLowerCase().includes(q));
      if (evMatch) {
        focusVenue(v);
        setSelectedEvent(evMatch);
        setOpMode("venue");
        setStatusMsg(`Focused on Event ${evMatch.code} at ${v.code}.`);
        return;
      }
      const incMatch = (v.active_incidents || []).find((inc: any) => inc.code.toLowerCase().includes(q));
      if (incMatch) {
        focusVenue(v);
        setOpMode("crisis");
        setStatusMsg(`Focused on Crisis ${incMatch.code} at ${v.code}.`);
        return;
      }
    }
    const volMatch = (data.volunteer_layer?.roster || []).find((w: any) => w.code.toLowerCase().includes(q) || w.name.toLowerCase().includes(q));
    if (volMatch) {
      setOpMode("volunteer");
      setStatusMsg(`Located Volunteer ${volMatch.code} (${volMatch.name}) in Volunteer Operations Layer.`);
      return;
    }
    setStatusMsg(`No entity matched '${searchText}'. Try VEN-03, EVT-014, VOL-01, or an INC code.`);
  };

  const handleOperationalAction = async (action: string, extra?: any) => {
    setBusy(true);
    setStatusMsg(null);
    try {
      if (action === "reduce_budget") {
        const r = await apiFetch("/api/judge/step/reduce-budget", { method: "POST" });
        setStatusMsg(`Budget reduced to ₹${r.remaining_budget_inr?.toLocaleString("en-IN")}.`);
      } else if (action === "close_venues") {
        const r = await apiFetch("/api/judge/step/close-two-venues", { method: "POST" });
        setStatusMsg(`Closed VEN-03 & VEN-04 (${(r.incident_codes || []).join(", ") || r.status}).`);
      } else if (action === "cancel_speaker") {
        const r = await apiFetch("/api/judge/step/cancel-speaker", { method: "POST" });
        setStatusMsg(`Speaker cancelled on ${r.event_code} (${r.incident_code}).`);
      } else if (action === "run_recovery") {
        const r = await apiFetch("/api/judge/step/run-recovery", { method: "POST" });
        setStatusMsg(`OR-Tools CP-SAT + 13 AI Agents generated ${r.recovery_plans?.length || 0} validated strategies. Preview in 3D or Approve.`);
        setOpMode("recovery");
      } else if (action === "run_ai") {
        const r = await apiFetch("/api/ai/analyze", {
          method: "POST",
          body: JSON.stringify({ task_type: "operational_query", prompt_text: "Analyze current Digital Twin venues, crowd bottlenecks, and risks." }),
        });
        setStatusMsg(`13-Agent Orchestrator completed run ${r.run_id}.`);
      } else if (action === "approve_plan" && extra) {
        const r = await apiFetch(`/api/crisis/plans/${extra.plan_id}/decide`, {
          method: "POST",
          body: JSON.stringify({
            decision: "approve",
            decision_notes: `Digital Twin human authorization (${extra.strategy_name})`,
            expected_schedule_version: extra.base_schedule_version ?? data?.schedule_version ?? 1,
          }),
        });
        setPreviewPlanId(null);
        setSelectedVersion(null);
        setStatusMsg(`Committed ${extra.strategy_name} -> Approved Schedule v${r.new_schedule_version}! 3D Digital Twin synchronized.`);
      } else if (action === "reset") {
        await apiFetch("/api/judge/reset", { method: "POST" });
        setPreviewPlanId(null);
        setSelectedVersion(null);
        setSimMinutesOffset(0);
        setSimPlaying(false);
        setStatusMsg("Reset Digital Twin and database to solver-verified Baseline Schedule v1.");
      }
      await loadTwin();
      await refreshGlobalMeta();
    } catch (e: any) {
      setStatusMsg(e.message || "Action failed.");
    } finally {
      setBusy(false);
    }
  };

  const switchCameraMode = (mode: "aerial" | "free" | "first_person" | "third_person" | "venue" | "stage" | "crowd") => {
    setCameraMode(mode);
    if (mode === "aerial" || mode === "free") setCameraPreset({ position: [0, 82, 108], target: [0, 0, -8] });
    else if (mode === "first_person") setCameraPreset({ position: [-6, 1.75, 22], target: [-6, 1.7, -18] });
    else if (mode === "third_person") setCameraPreset({ position: [-6, 5.5, 28], target: [-6, 1.8, 12] });
    else if (mode === "stage") setCameraPreset({ position: [48, 14, 18], target: [48, 5, -14] });
    else if (mode === "crowd") setCameraPreset({ position: [14, 16, 20], target: [0, 1.5, 2] });
    else if (mode === "venue" && selectedVenue?.position) {
      const [x, , z] = selectedVenue.position;
      setCameraPreset({ position: [x + 22, 22, z + 26], target: [x, 4, z] });
    }
  };

  const previewPlan = (data?.proposed_recovery_plans || []).find((p: any) => p.plan_id === previewPlanId) || null;
  const bva = data?.before_after_comparison || {};
  const ci = data?.crisis_impacts || {};
  const categories = ["ALL", "Keynote", "Flagship", "Robotics", "Tech", "Cultural", "Workshop", "Gaming"];

  const simDay = Math.floor(simMinutesOffset / (12 * 60)) + 1;
  const simDayMin = simMinutesOffset % (12 * 60);
  const simClockStr = `Day ${simDay} • ${String(9 + Math.floor(simDayMin / 60)).padStart(2, "0")}:${String(simDayMin % 60).padStart(2, "0")} (SIM ${simSpeed}x)`;

  return (
    <div className="space-y-3">
      {/* Header & Environment Bar */}
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-xl font-bold text-white flex flex-wrap items-center gap-2">
            Intelligent 3D Festival Campus Digital Twin
            <span className="text-xs px-2 py-0.5 rounded-full bg-cyan-500/15 text-cyan-300 border border-cyan-500/30 font-mono">
              Approved v{data?.schedule_version || 1}{data?.is_historical_time_travel ? ` (Replay v${data.viewing_schedule_version})` : ""}
            </span>
            <span className={`text-[11px] px-2 py-0.5 rounded-full font-mono flex items-center gap-1 ${wsStatus === "connected" ? "bg-emerald-500/15 text-emerald-300 border border-emerald-500/30" : wsStatus === "reconnecting" ? "bg-amber-500/15 text-amber-300 border border-amber-500/30" : "bg-slate-800 text-slate-400 border border-slate-700"}`}>
              <Radio className="w-3 h-3" /> {wsStatus === "connected" ? "WS LIVE SYNC" : wsStatus === "reconnecting" ? "RECONNECTING..." : "SYNC READY"}
            </span>
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">{data?.telemetry_disclosure}</p>
        </div>

        <div className="flex flex-wrap items-center gap-1.5 text-xs">
          <div className="flex items-center bg-slate-900 border border-slate-800 rounded-lg p-0.5">
            {[{ id: "day", label: "Day", icon: Sun }, { id: "dusk", label: "Dusk", icon: Sunset }, { id: "night", label: "Night", icon: Moon }].map((m) => {
              const Icon = m.icon;
              return (
                <button key={m.id} onClick={() => updateEnvironment({ time_of_day: m.id })} className={`flex items-center gap-1 px-2 py-1 rounded ${data?.time_of_day === m.id ? "bg-blue-600 text-white" : "text-slate-400 hover:text-white"}`}>
                  <Icon className="w-3.5 h-3.5" /> {m.label}
                </button>
              );
            })}
          </div>
          <div className="flex items-center bg-slate-900 border border-slate-800 rounded-lg p-0.5">
            {[{ id: "clear", label: "Clear" }, { id: "rain", label: "Rain" }, { id: "severe_storm", label: "Storm" }].map((w) => (
              <button key={w.id} onClick={() => updateEnvironment({ weather_state: w.id })} className={`flex items-center gap-1 px-2 py-1 rounded ${data?.weather_state === w.id ? "bg-violet-600 text-white" : "text-slate-400 hover:text-white"}`}>
                <CloudRain className="w-3 h-3" /> {w.label}
              </button>
            ))}
          </div>
          <button onClick={() => setSplitCompare(!splitCompare)} className={`flex items-center gap-1 px-2.5 py-1.5 rounded-lg border ${splitCompare ? "bg-violet-600/30 border-violet-400 text-violet-200" : "bg-slate-900 border-slate-700 text-slate-200"}`}>
            <Columns className="w-3.5 h-3.5" /> Split Compare
          </button>
          <button onClick={() => setUse2DFallback(!use2DFallback)} className="flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-slate-900 border border-slate-700 text-slate-200">
            <Map className="w-3.5 h-3.5 text-cyan-400" /> {use2DFallback ? "3D Twin" : "2D Map"}
          </button>
          <button onClick={loadTwin} className="flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-white">
            <RefreshCw className="w-3.5 h-3.5" /> Sync
          </button>
        </div>
      </div>

      {/* 10 Operational Modes + In-Twin Entity Search + Live Simulation Playback */}
      <div className="flex flex-wrap items-center justify-between gap-2 bg-slate-900/80 border border-slate-800 rounded-xl p-2 text-xs">
        <div className="flex flex-wrap gap-1">
          {OP_MODES.map((m) => (
            <button
              key={m.id}
              onClick={() => {
                setOpMode(m.id);
                if (m.id === "crowd") setCrowdMode("flow");
                else if (m.id === "overview") setCrowdMode("individuals");
              }}
              className={`px-2.5 py-1 rounded-lg font-semibold text-[11px] ${opMode === m.id ? "bg-blue-600 text-white" : "bg-slate-950 text-slate-400 hover:text-white border border-slate-800"}`}
            >
              {m.label}
            </button>
          ))}
        </div>

        <form onSubmit={handleEntitySearch} className="flex items-center gap-1.5">
          <div className="relative">
            <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-1/2 -translate-y-1/2" />
            <input
              value={searchText}
              onChange={(e) => setSearchText(e.target.value)}
              placeholder="Search VEN-03, EVT-014, VOL-01..."
              className="bg-slate-950 border border-slate-700 rounded-lg pl-7 pr-2.5 py-1 text-[11px] text-white w-52"
            />
          </div>
          <button type="submit" className="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-cyan-300 font-semibold text-[11px]">Focus</button>
        </form>

        {/* Controlled Live Operations Playback Clock */}
        <div className="flex items-center gap-1.5 bg-slate-950 border border-slate-800 rounded-lg px-2 py-1">
          <button onClick={() => setSimPlaying(!simPlaying)} className="text-cyan-300 hover:text-white" title={simPlaying ? "Pause Simulation" : "Start Simulation"}>
            {simPlaying ? <Pause className="w-3.5 h-3.5" /> : <Play className="w-3.5 h-3.5" />}
          </button>
          <span className="font-mono text-[10px] text-amber-200">{simClockStr}</span>
          {([1, 2, 5] as const).map((sp) => (
            <button key={sp} onClick={() => setSimSpeed(sp)} className={`px-1.5 py-0.5 rounded text-[10px] font-mono ${simSpeed === sp ? "bg-cyan-600 text-white" : "text-slate-400 hover:text-white"}`}>
              {sp}x
            </button>
          ))}
          <button onClick={() => { setSimPlaying(false); setSimMinutesOffset(0); }} className="text-slate-400 hover:text-white" title="Reset Simulated Clock">
            <RotateCcw className="w-3 h-3" />
          </button>
        </div>
      </div>

      {statusMsg && (
        <div className="text-xs bg-blue-950/50 border border-cyan-500/40 text-cyan-100 px-3 py-2 rounded-lg">{statusMsg}</div>
      )}

      {/* Before-and-After Operational Summary & Camera/Layer Strip */}
      <div className="flex flex-wrap items-center justify-between gap-2 bg-slate-900/75 border border-slate-800 rounded-xl p-2 text-xs">
        <div className="flex flex-wrap items-center gap-1">
          {["aerial", "first_person", "third_person", "free", "venue", "stage", "crowd"].map((id) => (
            <button key={id} onClick={() => switchCameraMode(id as any)} className={`px-2 py-1 rounded text-[11px] capitalize ${cameraMode === id ? "bg-cyan-600 text-white font-bold" : "bg-slate-950 text-slate-400 hover:text-white"}`}>
              {id.replace("_", " ")}
            </button>
          ))}
          <button onClick={() => switchCameraMode("aerial")} className="px-2 py-1 rounded text-[11px] text-amber-300 hover:bg-slate-800">Reset Cam</button>
        </div>

        <div className="flex flex-wrap items-center gap-1.5 text-[11px]">
          <span className="text-slate-300">Preserved: <strong className="text-white">{bva.approved_preserved ?? 30}/30</strong></span>
          <span className="text-slate-300">Relocated: <strong className="text-violet-300">{bva.relocated_events ?? 0}</strong></span>
          <span className="text-slate-300">Closed: <strong className="text-red-400">{bva.closed_venues ?? 0}</strong></span>
          <span className="text-slate-300">Impacts: <strong className="text-amber-300">{ci.direct_event_count ?? 0}D/{ci.cascading_event_count ?? 0}C</strong></span>
          <span className="text-slate-300">Budget: <strong className="text-emerald-300">₹{(bva.current_remaining_budget_inr ?? 500000).toLocaleString("en-IN")}</strong></span>
          <button onClick={() => setShowHeatmap(!showHeatmap)} className={`px-2 py-0.5 rounded border ${showHeatmap ? "bg-emerald-500/15 border-emerald-500/40 text-emerald-300" : "bg-slate-800 border-slate-700 text-slate-400"}`}>
            <Layers className="w-3 h-3 inline mr-1" />Heatmap
          </button>
          <select aria-label="Crowd Display Mode" value={crowdMode} onChange={(e) => setCrowdMode(e.target.value as any)} className="bg-slate-800 border border-slate-700 rounded px-1.5 py-0.5 text-cyan-200">
            <option value="individuals">Crowd: 8-Role Humans</option>
            <option value="density">Crowd: Density</option>
            <option value="flow">Crowd: Flow</option>
          </select>
          <select aria-label="Graphics Quality" value={graphicsQuality} onChange={(e) => setGraphicsQuality(e.target.value as any)} className="bg-slate-800 border border-slate-700 rounded px-1.5 py-0.5 text-emerald-200">
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
            <option value="ultra">Ultra</option>
          </select>
          <select aria-label="Filter Event Category" value={categoryFilter} onChange={(e) => setCategoryFilter(e.target.value)} className="bg-slate-800 border border-slate-700 rounded px-1.5 py-0.5 text-slate-200">
            {categories.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
      </div>

      {/* Main Viewport (+ Optional Split-Screen Baseline v1 Comparison) + Operational Control Panel */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <div className="lg:col-span-8 h-[580px] flex gap-3">
          {splitCompare && (
            <div className="w-1/2 h-full">
              <FallbackMap2D
                data={baselineData || data}
                selectedVenueId={selectedVenue?.id || null}
                onSelectVenue={handleSelectVenue}
                showAccessibilityRoutes={showAccessibility}
                showTransportRoutes={showTransport}
              />
            </div>
          )}
          <div className={`${splitCompare ? "w-1/2" : "w-full"} h-full`}>
            {use2DFallback ? (
              <FallbackMap2D
                data={data}
                selectedVenueId={selectedVenue?.id || null}
                onSelectVenue={handleSelectVenue}
                showAccessibilityRoutes={showAccessibility}
                showTransportRoutes={showTransport}
                previewPlan={previewPlan}
              />
            ) : (
              <CampusTwin3D
                data={data}
                selectedVenueId={selectedVenue?.id || null}
                onSelectVenue={handleSelectVenue}
                categoryFilter={categoryFilter}
                showHeatmap={showHeatmap}
                showAccessibilityRoutes={showAccessibility}
                showTransportRoutes={showTransport}
                cameraTarget={cameraPreset}
                cameraMode={cameraMode}
                crowdDisplayMode={crowdMode}
                graphicsQuality={graphicsQuality}
                previewPlan={previewPlan}
              />
            )}
          </div>
        </div>

        <div className="lg:col-span-4 bg-slate-900/80 border border-slate-800 rounded-2xl p-4 h-[580px] overflow-y-auto">
          <TwinOperationalPanel
            opMode={opMode}
            data={data}
            selectedVenue={selectedVenue}
            selectedEvent={selectedEvent}
            onSelectEvent={setSelectedEvent}
            onSelectVenueById={(vid) => {
              const v = (data?.venues || []).find((x: any) => x.id === vid);
              if (v) focusVenue(v);
            }}
            previewPlanId={previewPlanId}
            onSelectPreviewPlan={setPreviewPlanId}
            busy={busy}
            onRunAction={handleOperationalAction}
            selectedVersion={selectedVersion}
            onSelectVersion={(v) => setSelectedVersion(v)}
            userRole={user?.role || "organizer"}
          />
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between text-[11px] text-slate-400">
        <span>Data Pipeline: PostgreSQL/SQLite -&gt; FastAPI -&gt; OR-Tools CP-SAT -&gt; WebSocket /ws/live -&gt; 3D Digital Twin</span>
        <div className="flex gap-3">
          <Link href="/judge-mode" className="text-violet-300 hover:underline">13-Step Judge Mode -&gt;</Link>
          <Link href="/impact-graph" className="text-cyan-300 hover:underline">Crisis Impact Graph -&gt;</Link>
          <Link href="/explainable-ai" className="text-emerald-300 hover:underline">Explainable AI Center -&gt;</Link>
        </div>
      </div>
    </div>
  );
}
