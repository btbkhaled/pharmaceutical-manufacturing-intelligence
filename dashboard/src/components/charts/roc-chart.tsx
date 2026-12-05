"use client";

import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { AXIS_PROPS, COLORS, GRID_PROPS, SERIES_COLORS } from "./chart-config";
import { ChartTooltip } from "./tooltip";

export function RocChart({
  curves,
  height = 280,
}: {
  curves: { name: string; data: { fpr: number; tpr: number }[] }[];
  height?: number;
}) {
  const merged: Record<string, number | string>[] = [];
  const maxLength = Math.max(...curves.map((curve) => curve.data.length), 0);
  for (let index = 0; index < maxLength; index += 1) {
    const row: Record<string, number | string> = {};
    curves.forEach((curve) => {
      const point = curve.data[index];
      if (point) {
        row.fpr = point.fpr;
        row[curve.name] = point.tpr;
      }
    });
    merged.push(row);
  }
  return (
    <div style={{ height }} className="w-full">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={merged} margin={{ top: 8, right: 12, bottom: 4, left: 0 }}>
          <CartesianGrid {...GRID_PROPS} />
          <XAxis type="number" dataKey="fpr" domain={[0, 1]} {...AXIS_PROPS} label={{ value: "False positive rate", position: "insideBottom", offset: -4, fill: "#7890ad", fontSize: 10 }} />
          <YAxis type="number" domain={[0, 1]} {...AXIS_PROPS} width={46} label={{ value: "True positive rate", angle: -90, position: "insideLeft", fill: "#7890ad", fontSize: 10 }} />
          <Tooltip content={<ChartTooltip />} />
          <Legend verticalAlign="top" height={28} iconType="circle" iconSize={6} />
          <ReferenceLine
            segment={[
              { x: 0, y: 0 },
              { x: 1, y: 1 },
            ]}
            stroke={COLORS.muted}
            strokeDasharray="4 4"
            strokeOpacity={0.5}
          />
          {curves.map((curve, index) => (
            <Line
              key={curve.name}
              type="monotone"
              dataKey={curve.name}
              stroke={SERIES_COLORS[index % SERIES_COLORS.length]}
              strokeWidth={2.2}
              dot={false}
              connectNulls
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
