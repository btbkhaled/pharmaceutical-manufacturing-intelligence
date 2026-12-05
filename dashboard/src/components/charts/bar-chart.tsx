"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { AXIS_PROPS, GRID_PROPS, SERIES_COLORS } from "./chart-config";
import { ChartTooltip } from "./tooltip";

export type BarSeries = { key: string; label: string; color?: string };

export function BarChartBlock({
  data,
  xKey,
  series,
  height = 300,
  horizontal = false,
  xLabel,
  yLabel,
  colorByValue = false,
}: {
  data: Record<string, number | string | null>[];
  xKey: string;
  series: BarSeries[];
  height?: number;
  horizontal?: boolean;
  xLabel?: string;
  yLabel?: string;
  colorByValue?: boolean;
}) {
  return (
    <div style={{ height }} className="w-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          data={data}
          layout={horizontal ? "vertical" : "horizontal"}
          margin={{ top: 8, right: 16, bottom: 4, left: horizontal ? 8 : 0 }}
        >
          <CartesianGrid {...GRID_PROPS} horizontal={!horizontal} vertical={horizontal} />
          {horizontal ? (
            <>
              <XAxis type="number" {...AXIS_PROPS} label={xLabel ? { value: xLabel, position: "insideBottom", offset: -4, fill: "#7890ad", fontSize: 10 } : undefined} />
              <YAxis type="category" dataKey={xKey} {...AXIS_PROPS} width={150} />
            </>
          ) : (
            <>
              <XAxis dataKey={xKey} {...AXIS_PROPS} label={xLabel ? { value: xLabel, position: "insideBottom", offset: -4, fill: "#7890ad", fontSize: 10 } : undefined} />
              <YAxis {...AXIS_PROPS} label={yLabel ? { value: yLabel, angle: -90, position: "insideLeft", fill: "#7890ad", fontSize: 10 } : undefined} width={48} />
            </>
          )}
          <Tooltip content={<ChartTooltip />} />
          {series.length > 1 ? <Legend verticalAlign="top" height={28} iconType="circle" iconSize={6} /> : null}
          {series.map((item, index) => (
            <Bar
              key={item.key}
              dataKey={item.key}
              name={item.label}
              fill={item.color ?? SERIES_COLORS[index % SERIES_COLORS.length]}
              radius={horizontal ? [0, 6, 6, 0] : [6, 6, 0, 0]}
              maxBarSize={horizontal ? 20 : 38}
              opacity={0.9}
            >
              {colorByValue
                ? data.map((_, cellIndex) => (
                    <Cell key={`cell-${cellIndex}`} fill={SERIES_COLORS[cellIndex % SERIES_COLORS.length]} />
                  ))
                : null}
            </Bar>
          ))}
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
