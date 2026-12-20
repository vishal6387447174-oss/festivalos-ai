"use client";

import React from "react";
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

const COLORS = ["#4f46e5", "#0284c7", "#7c3aed", "#059669", "#d97706"];

interface RubricBarChartProps {
  data: Array<{ fullLabel: string; earned: number; max: number }>;
}

export default function RubricBarChart({ data }: RubricBarChartProps) {
  return (
    <div className="h-56">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data} margin={{ top: 10, right: 20, left: 0, bottom: 10 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey="fullLabel" stroke="#475569" fontSize={11} fontWeight={600} />
          <YAxis domain={[0, 30]} stroke="#475569" fontSize={11} />
          <Tooltip
            contentStyle={{
              backgroundColor: "#ffffff",
              border: "1px solid #cbd5e1",
              borderRadius: "12px",
              fontSize: "12px",
              color: "#0f172a",
            }}
          />
          <Bar
            dataKey="earned"
            name="Points Earned"
            radius={[8, 8, 0, 0]}
            isAnimationActive={false}
            background={{ fill: "#f1f5f9", radius: 8 }}
          >
            {data.map((_, idx) => (
              <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
