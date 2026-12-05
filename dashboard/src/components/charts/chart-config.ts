export const COLORS = {
  teal: "#2dd4bf",
  tealSoft: "#5eead4",
  cyan: "#38bdf8",
  amber: "#fbbf24",
  rose: "#fb7185",
  violet: "#a78bfa",
  green: "#34d399",
  muted: "#7890ad",
  grid: "rgba(120,144,173,0.14)",
};

export const SERIES_COLORS = [
  COLORS.teal,
  COLORS.cyan,
  COLORS.amber,
  COLORS.violet,
  COLORS.rose,
  COLORS.green,
];

export const AXIS_PROPS = {
  stroke: "rgba(120,144,173,0.45)",
  tick: { fill: "#7890ad", fontSize: 10 },
  tickLine: false,
  axisLine: false,
} as const;

export const GRID_PROPS = {
  stroke: "rgba(120,144,173,0.12)",
  strokeDasharray: "3 5",
  vertical: false,
} as const;

export function lerpColor(a: string, b: string, t: number): string {
  const parse = (hex: string) => {
    const raw = hex.replace("#", "");
    return [parseInt(raw.slice(0, 2), 16), parseInt(raw.slice(2, 4), 16), parseInt(raw.slice(4, 6), 16)];
  };
  const [r1, g1, b1] = parse(a);
  const [r2, g2, b2] = parse(b);
  const mix = (x: number, y: number) => Math.round(x + (y - x) * Math.max(0, Math.min(1, t)));
  return `rgb(${mix(r1, r2)}, ${mix(g1, g2)}, ${mix(b1, b2)})`;
}

export function heatColor(t: number): string {
  const clamped = Math.max(0, Math.min(1, t));
  if (clamped < 0.25) return lerpColor("#0b1a2c", "#134e4a", clamped / 0.25);
  if (clamped < 0.55) return lerpColor("#134e4a", "#0f766e", (clamped - 0.25) / 0.3);
  if (clamped < 0.8) return lerpColor("#0f766e", "#f59e0b", (clamped - 0.55) / 0.25);
  return lerpColor("#f59e0b", "#fb7185", (clamped - 0.8) / 0.2);
}
