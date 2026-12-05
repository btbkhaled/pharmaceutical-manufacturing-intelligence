"use client";

import {
  CartesianGrid,
  Cell,
  ReferenceLine,
  ResponsiveContainer,
  Scatter,
  ScatterChart,
  Tooltip,
  XAxis,
  YAxis,
  ZAxis,
} from "recharts";

import { AXIS_PROPS, GRID_PROPS, heatColor } from "./chart-config";

type Point = Record<string, number | string | null>;

function ScatterTooltip({ active, payload }: { active?: boolean; payload?: { payload: Point }[] }) {
  if (!active || !payload?.length) return null;
  const point = payload[0].payload;
  return (
    <div className="chart-tooltip max-w-[240px]">
      {Object.entries(point)
        .filter(([key]) => !key.startsWith("_"))
        .slice(0, 8)
        .map(([key, value]) => (
          <div key={key} className="flex items-center justify-between gap-4">
            <span className="text-muted">{key.replaceAll("_", " ")}</span>
            <span className="mono text-white">
              {typeof value === "number" ? (Math.abs(value) < 1 ? value.toFixed(3) : value.toFixed(1)) : String(value)}
            </span>
          </div>
        ))}
    </div>
  );
}

export function ScatterChartBlock({
  data,
  xKey,
  yKey,
  xLabel,
  yLabel,
  height = 320,
  colorKey,
  sizeKey,
  identity = false,
  target,
  xRefs = [],
  yRefs = [],
}: {
  data: Point[];
  xKey: string;
  yKey: string;
  xLabel: string;
  yLabel: string;
  height?: number;
  colorKey?: string;
  sizeKey?: string;
  identity?: boolean;
  target?: { x?: number; y?: number };
  xRefs?: number[];
  yRefs?: number[];
}) {
  const values = data
    .map((point) => (colorKey ? Number(point[colorKey]) : null))
    .filter((value): value is number => value !== null && Number.isFinite(value));
  const min = values.length ? Math.min(...values) : 0;
  const max = values.length ? Math.max(...values) : 1;
  const span = max - min || 1;
  const allX = data.map((p) => Number(p[xKey])).filter(Number.isFinite);
  const allY = data.map((p) => Number(p[yKey])).filter(Number.isFinite);
  const lo = Math.min(...allX, ...allY);
  const hi = Math.max(...allX, ...allY);
  return (
    <div style={{ height }} className="w-full">
      <ResponsiveContainer width="100%" height="100%">
        <ScatterChart margin={{ top: 8, right: 16, bottom: 6, left: 0 }}>
          <CartesianGrid {...GRID_PROPS} />
          <XAxis type="number" dataKey={xKey} name={xLabel} {...AXIS_PROPS} domain={["auto", "auto"]} label={{ value: xLabel, position: "insideBottom", offset: -4, fill: "#7890ad", fontSize: 10 }} />
          <YAxis type="number" dataKey={yKey} name={yLabel} {...AXIS_PROPS} domain={["auto", "auto"]} width={48} label={{ value: yLabel, angle: -90, position: "insideLeft", fill: "#7890ad", fontSize: 10 }} />
          {sizeKey ? <ZAxis type="number" dataKey={sizeKey} range={[24, 160]} /> : null}
          <Tooltip content={<ScatterTooltip />} cursor={{ strokeDasharray: "3 3", stroke: "rgba(45,212,191,0.3)" }} />
          {identity ? (
            <ReferenceLine
              segment={[
                { x: lo, y: lo },
                { x: hi, y: hi },
              ]}
              stroke="rgba(120,144,173,0.65)"
              strokeDasharray="4 4"
            />
          ) : null}
          {target?.x ? <ReferenceLine x={target.x} stroke="#fbbf24" strokeDasharray="4 4" strokeOpacity={0.45} /> : null}
          {target?.y ? <ReferenceLine y={target.y} stroke="#fbbf24" strokeDasharray="4 4" strokeOpacity={0.45} /> : null}
          {xRefs.map((value) => (
            <ReferenceLine key={`x-${value}`} x={value} stroke="#fbbf24" strokeDasharray="4 4" strokeOpacity={0.35} />
          ))}
          {yRefs.map((value) => (
            <ReferenceLine key={`y-${value}`} y={value} stroke="#fbbf24" strokeDasharray="4 4" strokeOpacity={0.35} />
          ))}
          <Scatter data={data} fill="#2dd4bf">
            {data.map((point, index) => (
              <Cell
                key={`cell-${index}`}
                fill={colorKey ? heatColor((Number(point[colorKey]) - min) / span) : "#2dd4bf"}
                fillOpacity={0.82}
                stroke="rgba(5,9,18,0.4)"
                strokeWidth={0.5}
              />
            ))}
          </Scatter>
        </ScatterChart>
      </ResponsiveContainer>
    </div>
  );
}
