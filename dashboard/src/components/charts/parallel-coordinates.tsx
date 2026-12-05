"use client";

import { useMemo } from "react";

import { COLORS, heatColor } from "./chart-config";

type Row = Record<string, number | string | null>;

export function ParallelCoordinates({
  data,
  dimensions,
  colorKey,
  height = 360,
}: {
  data: Row[];
  dimensions: { key: string; label: string }[];
  colorKey?: string;
  height?: number;
}) {
  const width = 860;
  const pad = { left: 80, right: 50, top: 30, bottom: 40 };
  const ranges = useMemo(() => {
    return dimensions.map((dimension) => {
      const values = data.map((row) => Number(row[dimension.key])).filter(Number.isFinite);
      return { min: Math.min(...values), max: Math.max(...values) };
    });
  }, [data, dimensions]);

  const colorValues = data.map((row) => Number(row[colorKey ?? dimensions[0].key])).filter(Number.isFinite);
  const colorMin = Math.min(...colorValues);
  const colorMax = Math.max(...colorValues);
  const colorSpan = colorMax - colorMin || 1;

  const x = (index: number) => pad.left + (index / Math.max(1, dimensions.length - 1)) * (width - pad.left - pad.right);
  const y = (value: number, index: number) => {
    const { min, max } = ranges[index];
    const t = (value - min) / (max - min || 1);
    return pad.top + (1 - t) * (height - pad.top - pad.bottom);
  };

  return (
    <div className="w-full overflow-x-auto scrollbar-thin">
      <svg viewBox={`0 0 ${width} ${height}`} className="min-w-[760px] w-full" role="img" aria-label="Parallel coordinates">
        {dimensions.map((dimension, index) => (
          <g key={dimension.key}>
            <line x1={x(index)} x2={x(index)} y1={pad.top} y2={height - pad.bottom} stroke="rgba(120,144,173,0.22)" strokeDasharray="3 4" />
            <text x={x(index)} y={height - 14} textAnchor="middle" fill="#8aa0bc" fontSize="9">
              {dimension.label}
            </text>
            <text x={x(index)} y={pad.top - 10} textAnchor="middle" fill="#5c7693" fontSize="8">
              {ranges[index].max.toFixed(1)}
            </text>
            <text x={x(index)} y={height - pad.bottom + 12} textAnchor="middle" fill="#5c7693" fontSize="8">
              {ranges[index].min.toFixed(1)}
            </text>
          </g>
        ))}
        {data.map((row, rowIndex) => {
          const points = dimensions.map((dimension, index) => `${x(index)},${y(Number(row[dimension.key]), index)}`).join(" ");
          const colorValue = Number(row[colorKey ?? dimensions[0].key]);
          const color = heatColor((colorValue - colorMin) / colorSpan);
          return (
            <polyline
              key={rowIndex}
              points={points}
              fill="none"
              stroke={color}
              strokeWidth={1.4}
              strokeOpacity={0.48}
              strokeLinejoin="round"
            >
              <title>{dimensions.map((d) => `${d.label}: ${Number(row[d.key]).toFixed(3)}`).join(" · ")}</title>
            </polyline>
          );
        })}
        <text x={pad.left} y={16} fill={COLORS.muted} fontSize="9">
          low
        </text>
        <text x={width - pad.right} y={16} fill={COLORS.muted} fontSize="9" textAnchor="end">
          high
        </text>
      </svg>
    </div>
  );
}
