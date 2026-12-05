"use client";

import {
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
} from "recharts";

import { COLORS } from "./chart-config";
import { ChartTooltip } from "./tooltip";

export function RadarChartBlock({
  data,
  height = 300,
  showTarget = true,
}: {
  data: { axis: string; value: number; target?: number }[];
  height?: number;
  showTarget?: boolean;
}) {
  return (
    <div style={{ height }} className="w-full">
      <ResponsiveContainer width="100%" height="100%">
        <RadarChart data={data} outerRadius="70%">
          <PolarGrid stroke="rgba(120,144,173,0.18)" />
          <PolarAngleAxis dataKey="axis" tick={{ fill: "#8aa0bc", fontSize: 10 }} />
          <PolarRadiusAxis angle={90} domain={[0, 100]} tick={false} axisLine={false} />
          <Tooltip content={<ChartTooltip />} />
          <Radar name="Prediction" dataKey="value" stroke={COLORS.teal} fill={COLORS.teal} fillOpacity={0.18} strokeWidth={2} />
          {showTarget ? (
            <Radar name="Target" dataKey="target" stroke={COLORS.amber} fill={COLORS.amber} fillOpacity={0.04} strokeDasharray="4 4" strokeWidth={1.4} />
          ) : null}
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
}
