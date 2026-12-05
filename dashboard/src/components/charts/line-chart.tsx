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

import { AXIS_PROPS, GRID_PROPS, SERIES_COLORS } from "./chart-config";
import { ChartTooltip } from "./tooltip";

export type LineSeries = {
  key: string;
  label: string;
  color?: string;
  dash?: string;
  width?: number;
  dot?: boolean;
};

export function LineChartBlock({
  data,
  xKey,
  series,
  height = 280,
  xLabel,
  yLabel,
  yDomain,
  reference,
  showLegend = true,
}: {
  data: Record<string, number | string | null>[];
  xKey: string;
  series: LineSeries[];
  height?: number;
  xLabel?: string;
  yLabel?: string;
  yDomain?: [number | "auto", number | "auto"];
  reference?: { y: number; label?: string; color?: string }[];
  showLegend?: boolean;
}) {
  return (
    <div style={{ height }} className="w-full">
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 8, right: 12, bottom: 4, left: 0 }}>
          <CartesianGrid {...GRID_PROPS} />
          <XAxis dataKey={xKey} {...AXIS_PROPS} label={xLabel ? { value: xLabel, position: "insideBottom", offset: -4, fill: "#7890ad", fontSize: 10 } : undefined} />
          <YAxis {...AXIS_PROPS} domain={yDomain} label={yLabel ? { value: yLabel, angle: -90, position: "insideLeft", fill: "#7890ad", fontSize: 10 } : undefined} width={48} />
          <Tooltip content={<ChartTooltip />} />
          {showLegend ? <Legend verticalAlign="top" height={28} iconType="circle" iconSize={6} /> : null}
          {reference?.map((ref) => (
            <ReferenceLine
              key={`${ref.y}-${ref.label}`}
              y={ref.y}
              stroke={ref.color ?? "#fbbf24"}
              strokeDasharray="4 4"
              strokeOpacity={0.55}
              label={{ value: ref.label, fill: "#fbbf24", fontSize: 9, position: "insideTopRight" }}
            />
          ))}
          {series.map((item, index) => (
            <Line
              key={item.key}
              type="monotone"
              dataKey={item.key}
              name={item.label}
              stroke={item.color ?? SERIES_COLORS[index % SERIES_COLORS.length]}
              strokeWidth={item.width ?? 2.2}
              strokeDasharray={item.dash}
              dot={item.dot ? { r: 2.2, strokeWidth: 0 } : false}
              activeDot={{ r: 4, strokeWidth: 0 }}
              connectNulls
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
