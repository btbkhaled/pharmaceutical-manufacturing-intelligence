"use client";

import {
  Area,
  AreaChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { AXIS_PROPS, GRID_PROPS, SERIES_COLORS } from "./chart-config";
import { ChartTooltip } from "./tooltip";

export type AreaSeries = { key: string; label: string; color?: string };

export function AreaChartBlock({
  data,
  xKey,
  series,
  height = 280,
  xLabel,
  yLabel,
  stacked = false,
}: {
  data: Record<string, number | string | null>[];
  xKey: string;
  series: AreaSeries[];
  height?: number;
  xLabel?: string;
  yLabel?: string;
  stacked?: boolean;
}) {
  return (
    <div style={{ height }} className="w-full">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data} margin={{ top: 8, right: 12, bottom: 4, left: 0 }}>
          <defs>
            {series.map((item, index) => {
              const color = item.color ?? SERIES_COLORS[index % SERIES_COLORS.length];
              return (
                <linearGradient key={item.key} id={`area-${item.key}`} x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor={color} stopOpacity={0.32} />
                  <stop offset="100%" stopColor={color} stopOpacity={0.02} />
                </linearGradient>
              );
            })}
          </defs>
          <CartesianGrid {...GRID_PROPS} />
          <XAxis dataKey={xKey} {...AXIS_PROPS} label={xLabel ? { value: xLabel, position: "insideBottom", offset: -4, fill: "#7890ad", fontSize: 10 } : undefined} />
          <YAxis {...AXIS_PROPS} label={yLabel ? { value: yLabel, angle: -90, position: "insideLeft", fill: "#7890ad", fontSize: 10 } : undefined} width={48} />
          <Tooltip content={<ChartTooltip />} />
          <Legend verticalAlign="top" height={28} iconType="circle" iconSize={6} />
          {series.map((item, index) => (
            <Area
              key={item.key}
              type="monotone"
              dataKey={item.key}
              name={item.label}
              stackId={stacked ? "1" : undefined}
              stroke={item.color ?? SERIES_COLORS[index % SERIES_COLORS.length]}
              strokeWidth={2}
              fill={`url(#area-${item.key})`}
              connectNulls
            />
          ))}
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}
