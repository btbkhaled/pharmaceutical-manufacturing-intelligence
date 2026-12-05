"use client";

import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";

import { SERIES_COLORS } from "./chart-config";

function DonutTooltip({ active, payload }: { active?: boolean; payload?: { name: string; value: number }[] }) {
  if (!active || !payload?.length) return null;
  const item = payload[0];
  return (
    <div className="chart-tooltip">
      <div className="text-muted">{item.name}</div>
      <div className="mono text-white">{(item.value * 100).toFixed(1)}%</div>
    </div>
  );
}

export function DonutChartBlock({
  data,
  height = 260,
  label,
}: {
  data: { name: string; value: number }[];
  height?: number;
  label?: string;
}) {
  return (
    <div className="relative" style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie data={data} dataKey="value" nameKey="name" innerRadius="62%" outerRadius="88%" paddingAngle={2} stroke="none">
            {data.map((entry, index) => (
              <Cell key={entry.name} fill={SERIES_COLORS[index % SERIES_COLORS.length]} fillOpacity={0.9} />
            ))}
          </Pie>
          <Tooltip content={<DonutTooltip />} />
        </PieChart>
      </ResponsiveContainer>
      {label ? (
        <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">
          <div className="metric-label">blend</div>
          <div className="display text-xl font-bold text-white">{label}</div>
        </div>
      ) : null}
    </div>
  );
}
