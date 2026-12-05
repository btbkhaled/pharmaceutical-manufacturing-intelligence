"use client";

import {
  Area,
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

export type IntervalPoint = {
  batch: number;
  observed: number;
  predicted: number;
  lower: number;
  upper: number;
  band: number;
};

export function IntervalChart({
  data,
  height = 320,
}: {
  data: IntervalPoint[];
  height?: number;
}) {
  return (
    <div style={{ height }} className="w-full">
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={data} margin={{ top: 8, right: 12, bottom: 4, left: 0 }}>
          <defs>
            <linearGradient id="band-gradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={COLORS.teal} stopOpacity={0.28} />
              <stop offset="100%" stopColor={COLORS.teal} stopOpacity={0.04} />
            </linearGradient>
          </defs>
          <CartesianGrid {...GRID_PROPS} />
          <XAxis dataKey="batch" {...AXIS_PROPS} label={{ value: "Batch (chronological holdout)", position: "insideBottom", offset: -4, fill: "#7890ad", fontSize: 10 }} />
          <YAxis {...AXIS_PROPS} width={46} label={{ value: "Tensile strength (MPa)", angle: -90, position: "insideLeft", fill: "#7890ad", fontSize: 10 }} />
          <Tooltip content={<ChartTooltip />} />
          <Legend verticalAlign="top" height={28} iconType="circle" iconSize={6} />
          <Area type="monotone" dataKey="lower" stackId="band" stroke="none" fill="transparent" />
          <Area type="monotone" dataKey="band" stackId="band" stroke="none" fill="url(#band-gradient)" name="90% interval" />
          <Line type="monotone" dataKey="predicted" stroke={COLORS.teal} strokeWidth={2} dot={false} name="Predicted" />
          <Scatter dataKey="observed" fill={COLORS.amber} name="Observed" />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
