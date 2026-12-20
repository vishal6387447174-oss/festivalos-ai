"use client";

import React from "react";

export default function FallbackMap2D({
  data,
  selectedVenueId,
  onSelectVenue,
}: {
  data: any;
  selectedVenueId: number | null;
  onSelectVenue: (v: any) => void;
}) {
  const toSvg = (x: number, z: number): [number, number] => [400 + x * 4.2, 260 + z * 3.6];

  return (
    <div className="w-full h-full rounded-2xl bg-[#f8fafc] p-4 flex flex-col">
      <div className="flex items-center justify-between text-xs text-slate-600 mb-2">
        <span className="font-extrabold text-indigo-700">2D Architectural Campus Floorplan (Live Synced)</span>
        <span>Click any room node to inspect capacity, operating cost &amp; assigned events</span>
      </div>
      <svg viewBox="0 0 800 520" className="w-full flex-1 rounded-xl bg-[#eef2fa] border border-slate-300">
        <line x1={30} y1={268} x2={770} y2={268} stroke="#cbd5e1" strokeWidth={18} />
        <line x1={375} y1={20} x2={375} y2={500} stroke="#cbd5e1" strokeWidth={16} />

        <defs>
          <marker id="mv-arrow" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto">
            <path d="M0,0 L0,6 L7,3 z" fill="#4f46e5" />
          </marker>
        </defs>
        {(data?.event_movements || []).map((mv: any) => {
          const [x1, y1] = toSvg(mv.from_pos[0], mv.from_pos[2]);
          const [x2, y2] = toSvg(mv.to_pos[0], mv.to_pos[2]);
          const mx = (x1 + x2) / 2;
          const my = (y1 + y2) / 2 - 24;
          return (
            <g key={`mv2d-${mv.event_id}`}>
              <path
                d={`M ${x1} ${y1} Q ${mx} ${my} ${x2} ${y2}`}
                fill="none"
                stroke="#4f46e5"
                strokeWidth={2.6}
                strokeDasharray="6 4"
                markerEnd="url(#mv-arrow)"
              />
              <text x={mx} y={my - 5} textAnchor="middle" fill="#312e81" fontSize={9.5} fontWeight="bold">
                {mv.event_code} ({mv.from_venue_code} → {mv.to_venue_code})
              </text>
            </g>
          );
        })}

        {(data?.venues || []).map((v: any) => {
          const [sx, sy] = toSvg(v.position[0], v.position[2]);
          const isClosed = v.status !== "open";
          const isSel = selectedVenueId === v.id;
          return (
            <g key={v.id} onClick={() => onSelectVenue(v)} className="cursor-pointer">
              <circle
                cx={sx}
                cy={sy}
                r={28}
                fill={isClosed ? "#fecdd3" : "#c7d2fe"}
                fillOpacity={0.75}
                stroke={isSel ? "#4f46e5" : isClosed ? "#e11d48" : "#6366f1"}
                strokeWidth={isSel ? 3.5 : 1.8}
              />
              <rect
                x={sx - 22}
                y={sy - 13}
                width={44}
                height={26}
                rx={6}
                fill={isClosed ? "#e11d48" : "#ffffff"}
                stroke={isClosed ? "#be123c" : "#4f46e5"}
                strokeWidth={1.8}
              />
              <text x={sx} y={sy + 3} textAnchor="middle" fill={isClosed ? "#ffffff" : "#1e1b4b"} fontSize={9.5} fontWeight="bold">
                {v.code}
              </text>
              <text x={sx} y={sy + 40} textAnchor="middle" fill="#0f172a" fontSize={10} fontWeight="600">
                {v.name.split(" ").slice(0, 2).join(" ")} ({isClosed ? "CLOSED" : `${v.capacity}p`})
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
