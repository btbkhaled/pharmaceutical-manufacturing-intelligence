"use client";

import {
  CartesianGrid,
  ComposedChart,
  Legend,
  Line,
  ResponsiveContainer,
  Scatter,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { AXIS_PROPS, COLORS, GRID_PROPS } from "./chart-config";
import { ChartTooltip } from "./tooltip";

export function CurveChart({
  data,
  height = 320,
}: {
  data: { pressure: number; observed: number; fitted: number }[];
  height?: number;
}) {
  return (
    <div style={{ height }} className="w-full">
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={data} margin={{ top: 8, right: 12, bottom: 4, left: 0 }}>
          <CartesianGrid {...GRID_PROPS} />
          <XAxis
            type="number"
            dataKey="pressure"
            {...AXIS_PROPS}
            label={{ value: "Compaction pressure (MPa)", position: "insideBottom", offset: -4, fill: "#7890ad", fontSize: 10 }}
          />
          <YAxis
            type="number"
            dataKey="observed"
            {...AXIS_PROPS}
            width={48}
            label={{ value: "Relative density", angle: -90, position: "insideLeft", fill: "#7890ad", fontSize: 10 }}
          />
          <Tooltip content={<ChartTooltip />} />
          <Legend verticalAlign="top" height={28} iconType="circle" iconSize={6} />
          <Scatter dataKey="observed" name="Experiment" fill={COLORS.teal} fillOpacity={0.55} />
          <Line type="monotone" dataKey="fitted" name="Heckel fit" stroke={COLORS.amber} strokeWidth={2.2} dot={false} />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
