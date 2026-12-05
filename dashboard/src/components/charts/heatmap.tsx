"use client";

import { heatColor } from "./chart-config";

export function RiskHeatmap({
  rows,
  columns,
  values,
}: {
  rows: string[];
  columns: string[];
  values: number[][];
}) {
  return (
    <div className="overflow-x-auto scrollbar-thin">
      <div
        className="min-w-[720px]"
        style={{ display: "grid", gridTemplateColumns: `160px repeat(${columns.length}, minmax(74px, 1fr))` }}
      >
        <div />
        {columns.map((column) => (
          <div key={column} className="px-1 pb-2 text-center text-[9px] font-semibold uppercase tracking-[0.08em] text-muted">
            {column}
          </div>
        ))}
        {rows.map((row, rowIndex) => (
          <div key={row} className="contents">
            <div className="flex items-center pr-2 text-[11px] text-mutedstrong">{row}</div>
            {columns.map((column, columnIndex) => {
              const value = values[rowIndex]?.[columnIndex] ?? 0;
              return (
                <div
                  key={`${row}-${column}`}
                  className="heat-cell m-1 flex h-11 items-center justify-center text-[10px] font-semibold text-white/90"
                  style={{ background: heatColor(value) }}
                  title={`${row} · ${column}: ${(value * 100).toFixed(1)}%`}
                >
                  {value >= 0.005 ? `${(value * 100).toFixed(0)}%` : "·"}
                </div>
              );
            })}
          </div>
        ))}
      </div>
    </div>
  );
}
