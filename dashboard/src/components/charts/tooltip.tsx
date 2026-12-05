"use client";

type TooltipPayload = {
  name?: string | number;
  value?: number | string;
  color?: string;
  dataKey?: string | number;
};

export function ChartTooltip({
  active,
  payload,
  label,
}: {
  active?: boolean;
  payload?: TooltipPayload[];
  label?: string | number;
}) {
  if (!active || !payload?.length) return null;
  return (
    <div className="chart-tooltip">
      {label !== undefined ? <div className="mb-1.5 text-[10px] uppercase tracking-[0.12em] text-muted">{label}</div> : null}
      {payload.map((item) => (
        <div key={`${item.dataKey}-${item.name}`} className="flex items-center gap-2">
          <span className="h-1.5 w-1.5 rounded-full" style={{ background: item.color ?? "#2dd4bf" }} />
          <span className="text-muted">{item.name}</span>
          <span className="mono ml-auto text-white">
            {typeof item.value === "number" ? item.value.toFixed(3) : item.value}
          </span>
        </div>
      ))}
    </div>
  );
}
