"use client";

import React, { useCallback, useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { GitFork, RefreshCw, ShieldAlert } from "lucide-react";
import { apiFetch } from "@/services/api";

const LANE_ORDER = ["sponsor", "budget", "venue", "speaker", "volunteer", "equipment", "event"];
const LANE_LABELS: Record<string, string> = {
  sponsor: "Sponsors",
  budget: "Budget",
  venue: "Venues",
  speaker: "Speakers",
  volunteer: "Volunteers",
  equipment: "Equipment",
  event: "Events",
};

export default function CrisisImpactGraphPage() {
  const [graph, setGraph] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [onlyAffected, setOnlyAffected] = useState(false);
  const [selectedNode, setSelectedNode] = useState<any>(null);

  const loadGraph = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await apiFetch("/api/intelligence/impact-graph");
      setGraph(res);
    } catch (e: any) {
      setError(e.message || "Failed to load Crisis Impact Graph.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadGraph();
  }, [loadGraph]);

  const layout = useMemo(() => {
    const rawNodes: any[] = graph?.nodes || [];
    const rawEdges: any[] = graph?.edges || [];
    const visibleNodes = onlyAffected ? rawNodes.filter((n) => n.impact !== "nominal") : rawNodes;
    const nodeIds = new Set(visibleNodes.map((n) => n.id));
    const visibleEdges = rawEdges.filter((e) => nodeIds.has(e.source) && nodeIds.has(e.target));

    const byLane: Record<string, any[]> = {};
    for (const lane of LANE_ORDER) byLane[lane] = [];
    for (const n of visibleNodes) {
      if (!byLane[n.entity_type]) byLane[n.entity_type] = [];
      byLane[n.entity_type].push(n);
    }

    const colWidth = 170;
    const positions: Record<string, { x: number; y: number; node: any }> = {};
    let maxRows = 1;
    LANE_ORDER.forEach((lane, colIdx) => {
      const list = byLane[lane] || [];
      maxRows = Math.max(maxRows, list.length);
      list.forEach((n, rowIdx) => {
        positions[n.id] = { x: 95 + colIdx * colWidth, y: 68 + rowIdx * 42, node: n };
      });
    });

    return {
      positions,
      visibleNodes,
      visibleEdges,
      width: Math.max(1180, LANE_ORDER.length * colWidth + 40),
      height: Math.max(460, maxRows * 42 + 95),
    };
  }, [graph, onlyAffected]);

  const s = graph?.summary || {};
  const bva = s.before_vs_after || {};
  const bc = s.budget_change || {};
  const sh = s.resource_shortages || {};

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-white flex items-center gap-2">
            <GitFork className="w-5 h-5 text-cyan-400" /> Crisis Impact Dependency Graph
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Live dependency chain across Sponsors, Budget, Venues, Speakers, Volunteers, Equipment, and Events — highlighting direct vs downstream impacts.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setOnlyAffected(!onlyAffected)}
            className={`px-3 py-2 rounded-xl text-xs font-semibold border ${
              onlyAffected ? "bg-red-500/20 border-red-500/50 text-red-200" : "bg-slate-900 border-slate-700 text-slate-300"
            }`}
          >
            {onlyAffected ? "Showing Affected Chain Only" : "Filter: Affected Chain Only"}
          </button>
          <button onClick={loadGraph} className="px-3.5 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-xs font-bold text-white flex items-center gap-1.5">
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} /> Refresh
          </button>
        </div>
      </div>

      {error && <div className="p-4 rounded-xl bg-red-950/40 border border-red-500/40 text-xs text-red-200">{error}</div>}

      <div className="grid grid-cols-2 md:grid-cols-5 gap-3 text-xs">
        <div className="p-3.5 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">Recovery Status</div>
          <div className="text-sm font-bold text-cyan-300 uppercase mt-1">{graph?.recovery_status || "nominal"}</div>
        </div>
        <div className="p-3.5 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">Affected Events</div>
          <div className="text-lg font-extrabold text-amber-300">{s.affected_event_count ?? 0}</div>
        </div>
        <div className="p-3.5 rounded-xl bg-slate-900/80 border border-red-500/30">
          <div className="text-slate-400">Direct Impact Nodes</div>
          <div className="text-lg font-extrabold text-red-400">{s.direct_impact_nodes ?? 0}</div>
        </div>
        <div className="p-3.5 rounded-xl bg-slate-900/80 border border-amber-500/30">
          <div className="text-slate-400">Downstream Nodes</div>
          <div className="text-lg font-extrabold text-amber-400">{s.downstream_impact_nodes ?? 0}</div>
        </div>
        <div className="p-3.5 rounded-xl bg-slate-900/80 border border-slate-800">
          <div className="text-slate-400">Budget Delta</div>
          <div className={`text-lg font-extrabold ${(bc.delta_inr ?? 0) < 0 ? "text-red-400" : "text-emerald-400"}`}>
            {(bc.delta_inr ?? 0) >= 0 ? "+" : ""}₹{(bc.delta_inr ?? 0).toLocaleString("en-IN")}
          </div>
        </div>
      </div>

      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
          <div className="flex items-center gap-4">
            <span className="flex items-center gap-1.5 text-red-300"><span className="w-3 h-3 rounded-full bg-red-500 inline-block" /> Direct Impact</span>
            <span className="flex items-center gap-1.5 text-amber-300"><span className="w-3 h-3 rounded-full bg-amber-500 inline-block" /> Downstream Cascading</span>
            <span className="flex items-center gap-1.5 text-slate-300"><span className="w-3 h-3 rounded-full bg-slate-600 inline-block" /> Nominal</span>
          </div>
          <span className="text-slate-400">Click any node to inspect its connected dependency chain</span>
        </div>

        <div className="overflow-auto rounded-xl bg-[#060c1b] border border-slate-800 max-h-[540px]">
          <svg width={layout.width} height={layout.height} className="block">
            {LANE_ORDER.map((lane, idx) => (
              <g key={lane}>
                <rect x={16 + idx * 170} y={10} width={156} height={28} rx={6} fill="#0f172a" stroke="#1e293b" />
                <text x={94 + idx * 170} y={28} textAnchor="middle" fill="#38bdf8" fontSize={11} fontWeight="bold">
                  {LANE_LABELS[lane]}
                </text>
              </g>
            ))}

            {layout.visibleEdges.map((ed: any, idx: number) => {
              const src = layout.positions[ed.source];
              const tgt = layout.positions[ed.target];
              if (!src || !tgt) return null;
              const isHl = selectedNode && (ed.source === selectedNode.id || ed.target === selectedNode.id);
              const color = ed.impact === "direct" ? "#ef4444" : ed.impact === "downstream" ? "#f59e0b" : "#334155";
              return (
                <line
                  key={idx}
                  x1={src.x}
                  y1={src.y}
                  x2={tgt.x}
                  y2={tgt.y}
                  stroke={isHl ? "#38bdf8" : color}
                  strokeWidth={isHl ? 2.5 : ed.impact === "nominal" ? 0.9 : 1.8}
                  strokeOpacity={isHl ? 0.95 : ed.impact === "nominal" ? 0.35 : 0.78}
                />
              );
            })}

            {layout.visibleNodes.map((n: any) => {
              const pos = layout.positions[n.id];
              if (!pos) return null;
              const isSel = selectedNode?.id === n.id;
              const stroke = isSel ? "#38bdf8" : n.impact === "direct" ? "#ef4444" : n.impact === "downstream" ? "#f59e0b" : "#334155";
              const fill = n.impact === "direct" ? "#450a0a" : n.impact === "downstream" ? "#451a03" : "#0f172a";
              const shortLabel = n.label.length > 20 ? n.label.slice(0, 19) + "…" : n.label;
              return (
                <g key={n.id} onClick={() => setSelectedNode(n)} className="cursor-pointer">
                  <rect x={pos.x - 74} y={pos.y - 14} width={148} height={28} rx={7} fill={fill} stroke={stroke} strokeWidth={isSel ? 2.4 : 1.4} />
                  <text x={pos.x} y={pos.y + 4} textAnchor="middle" fill="#f8fafc" fontSize={10} fontWeight="600">{shortLabel}</text>
                </g>
              );
            })}
          </svg>
        </div>

        {selectedNode && (
          <div className="p-3 rounded-xl bg-slate-950 border border-cyan-500/40 text-xs flex flex-wrap items-center justify-between gap-2">
            <div>
              <span className="font-mono text-cyan-400 uppercase mr-2">[{selectedNode.entity_type}]</span>
              <strong className="text-white">{selectedNode.label}</strong>
              {selectedNode.meta && <span className="ml-2 text-slate-400">({selectedNode.meta})</span>}
            </div>
            <div className="flex items-center gap-2">
              <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-200 uppercase text-[10px]">Status: {selectedNode.status}</span>
              <span className={`px-2 py-0.5 rounded uppercase text-[10px] font-bold ${selectedNode.impact === "direct" ? "bg-red-500/20 text-red-300" : selectedNode.impact === "downstream" ? "bg-amber-500/20 text-amber-300" : "bg-slate-800 text-slate-300"}`}>
                Impact: {selectedNode.impact}
              </span>
            </div>
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 text-xs">
        <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2">
          <h2 className="text-sm font-bold text-white">Before vs After Comparison</h2>
          <div className="space-y-1.5 text-slate-300">
            <div className="flex justify-between"><span>Baseline Events Scheduled</span><strong>{bva.baseline_events_scheduled ?? 30}</strong></div>
            <div className="flex justify-between"><span>Completed (Locked HC-12)</span><strong className="text-emerald-400">{bva.current_completed_locked ?? 0}</strong></div>
            <div className="flex justify-between"><span>Scheduled / Active / Delayed</span><strong className="text-cyan-300">{bva.current_scheduled_or_active ?? 0}</strong></div>
            <div className="flex justify-between"><span>Relocated From Baseline Venue</span><strong className="text-violet-300">{bva.events_relocated_from_baseline ?? 0}</strong></div>
            <div className="flex justify-between"><span>Cancelled Events</span><strong className="text-red-400">{bva.current_cancelled ?? 0}</strong></div>
          </div>
        </div>

        <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2">
          <h2 className="text-sm font-bold text-white">Resource Shortages &amp; Budget Shift</h2>
          <div className="space-y-1.5 text-slate-300">
            <div>Closed Venues: <strong className="text-red-300">{(sh.closed_venues || []).join(", ") || "None"}</strong></div>
            <div>Absent Volunteers: <strong className="text-amber-300">{sh.absent_volunteers ?? 0}</strong></div>
            <div>Faulted Equipment: <strong className="text-amber-300">{(sh.faulted_equipment || []).join(", ") || "None"}</strong></div>
            <div>Cancelled Speakers: <strong className="text-red-300">{(sh.cancelled_speakers || []).join(", ") || "None"}</strong></div>
            <div className="pt-1 border-t border-slate-800">
              Remaining Ceiling: <strong className="text-emerald-300">₹{(bc.current_remaining_inr ?? 0).toLocaleString("en-IN")}</strong> (Free: ₹{(bc.free_balance_inr ?? 0).toLocaleString("en-IN")})
            </div>
          </div>
        </div>

        <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 space-y-2">
          <h2 className="text-sm font-bold text-white flex items-center gap-1.5">
            <ShieldAlert className="w-4 h-4 text-amber-400" /> Remaining Unresolved Risks
          </h2>
          {(s.remaining_unresolved_risks || []).length === 0 ? (
            <div className="text-emerald-300">No high/critical unresolved risks detected.</div>
          ) : (
            <div className="space-y-1.5 max-h-40 overflow-y-auto">
              {s.remaining_unresolved_risks.map((rk: any) => (
                <div key={rk.code} className="p-2 rounded-lg bg-slate-950 border border-slate-800">
                  <span className="font-mono text-amber-300 mr-1.5">{rk.code}</span>
                  <span className="text-slate-200">{rk.title}</span>
                </div>
              ))}
            </div>
          )}
          <Link href="/explainable-ai" className="inline-block text-cyan-400 hover:underline pt-1">Open Explainable AI Center -&gt;</Link>
        </div>
      </div>
    </div>
  );
}
