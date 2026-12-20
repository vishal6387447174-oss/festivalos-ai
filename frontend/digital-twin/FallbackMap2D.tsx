"use client";

import React from "react";

export default function FallbackMap2D({
  data,
  selectedVenueId,
  onSelectVenue,
  showAccessibilityRoutes,
  showTransportRoutes,
  previewPlan = null,
}: {
  data: any;
  selectedVenueId: number | null;
  onSelectVenue: (v: any) => void;
  showAccessibilityRoutes: boolean;
  showTransportRoutes: boolean;
  previewPlan?: any | null;
}) {
  // Map [-85..85, -65..65] campus coords -> [0..800, 0..520] SVG viewBox
  const toSvg = (x: number, z: number): [number, number] => [
    400 + x * 4.2,
    260 + z * 3.6,
  ];

  return (
    <div className="w-full h-full rounded-2xl border border-slate-800 bg-[#071022] p-4 flex flex-col">
      <div className="flex items-center justify-between text-xs text-slate-400 mb-2">
        <span className="font-semibold text-cyan-300">2D Interactive Campus Vector Fallback Map (Live Synced)</span>
        <span>Click any venue node to inspect room capacity, operating cost & assigned events</span>
      </div>
      <svg viewBox="0 0 800 520" className="w-full flex-1 rounded-xl bg-[#091526] border border-slate-800/80">
        {/* Campus Roads */}
        <line x1={30} y1={268} x2={770} y2={268} stroke="#1e293b" strokeWidth={18} />
        <line x1={375} y1={20} x2={375} y2={500} stroke="#1e293b" strokeWidth={16} />

        {/* Transport Routes */}
        {showTransportRoutes &&
          (data?.transport_routes || []).map((tr: any) => {
            const pts = (tr.waypoints_3d || [])
              .map((w: number[]) => toSvg(w[0], w[2]).join(","))
              .join(" ");
            if (!pts) return null;
            return (
              <polyline
                key={`tr2d-${tr.id}`}
                points={pts}
                fill="none"
                stroke={tr.status === "active" ? "#38bdf8" : "#ef4444"}
                strokeWidth={2.5}
                strokeDasharray="6 4"
              />
            );
          })}

        {/* Accessibility Routes */}
        {showAccessibilityRoutes &&
          (data?.accessibility_routes || []).map((ar: any) => {
            const pts = (ar.waypoints_3d || [])
              .map((w: number[]) => toSvg(w[0], w[2]).join(","))
              .join(" ");
            if (!pts) return null;
            return (
              <polyline
                key={`acc2d-${ar.id}`}
                points={pts}
                fill="none"
                stroke="#10b981"
                strokeWidth={2.2}
              />
            );
          })}

        {/* Post-Crisis Event Movement Arrows */}
        <defs>
          <marker id="mv-arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
            <path d="M0,0 L0,6 L7,3 z" fill="#c084fc" />
          </marker>
        </defs>
        {(data?.event_movements || []).map((mv: any) => {
          const [x1, y1] = toSvg(mv.from_pos[0], mv.from_pos[2]);
          const [x2, y2] = toSvg(mv.to_pos[0], mv.to_pos[2]);
          const mx = (x1 + x2) / 2;
          const my = (y1 + y2) / 2 - 22;
          return (
            <g key={`mv2d-${mv.event_id}`}>
              <path
                d={`M ${x1} ${y1} Q ${mx} ${my} ${x2} ${y2}`}
                fill="none"
                stroke="#c084fc"
                strokeWidth={2.5}
                strokeDasharray="5 4"
                markerEnd="url(#mv-arrow)"
              />
              <text x={mx} y={my - 4} textAnchor="middle" fill="#e9d5ff" fontSize={9} fontWeight="bold">
                {mv.event_code} ({mv.from_venue_code}-&gt;{mv.to_venue_code})
              </text>
            </g>
          );
        })}

        {/* Proposed (Unapproved) Recovery Movement Arrows */}
        {(previewPlan?.proposed_movements || []).map((mv: any) => {
          const [x1, y1] = toSvg(mv.from_pos[0], mv.from_pos[2]);
          const [x2, y2] = toSvg(mv.to_pos[0], mv.to_pos[2]);
          const mx = (x1 + x2) / 2;
          const my = (y1 + y2) / 2 - 34;
          return (
            <g key={`pmv2d-${mv.event_id}`}>
              <path d={`M ${x1} ${y1} Q ${mx} ${my} ${x2} ${y2}`} fill="none" stroke="#facc15" strokeWidth={2.2} strokeDasharray="4 4" />
              <text x={mx} y={my - 4} textAnchor="middle" fill="#fef08a" fontSize={8.5} fontWeight="bold">
                [PROPOSED] {mv.event_code} ({mv.from_venue_code}-&gt;{mv.to_venue_code})
              </text>
            </g>
          );
        })}

        {/* Venues */}
        {(data?.venues || []).map((v: any) => {
          const [sx, sy] = toSvg(v.position[0], v.position[2]);
          const isClosed = v.status !== "open";
          const isSel = selectedVenueId === v.id;
          const fill = isClosed
            ? "#7f1d1d"
            : v.occupancy_pct >= 85
            ? "#9a3412"
            : "#1e3a8a";
          return (
            <g
              key={v.id}
              onClick={() => onSelectVenue(v)}
              className="cursor-pointer"
            >
              <circle
                cx={sx}
                cy={sy}
                r={28}
                fill={fill}
                fillOpacity={0.35}
                stroke={isSel ? "#22d3ee" : v.highlighted_by_recovery ? "#a855f7" : "#3b82f6"}
                strokeWidth={isSel ? 3 : 1.5}
              />
              <rect
                x={sx - 20}
                y={sy - 13}
                width={40}
                height={26}
                rx={5}
                fill={isClosed ? "#991b1b" : "#0f172a"}
                stroke={isClosed ? "#ef4444" : "#38bdf8"}
                strokeWidth={1.5}
              />
              <text x={sx} y={sy + 3} textAnchor="middle" fill="#f8fafc" fontSize={9} fontWeight="bold">
                {v.code}
              </text>
              <text x={sx} y={sy + 38} textAnchor="middle" fill="#cbd5e1" fontSize={10}>
                {v.name.split(" ").slice(0, 2).join(" ")} ({isClosed ? "CLOSED" : `${v.occupancy_pct}%`})
              </text>
            </g>
          );
        })}
      </svg>
      <div className="mt-2 text-[10px] text-amber-300/90">
        <strong>2D ARCHITECTURAL FLOORPLAN:</strong> Live-synced room capacities, closed-room indicators, and event relocation vectors.
      </div>
    </div>
  );
}