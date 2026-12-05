"use client";

import { useMemo, useState } from "react";

import { CurveChart } from "@/components/charts/curve-chart";
import { LineChartBlock } from "@/components/charts/line-chart";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

type Curve = { pressure_mpa: number[]; density_g_cm3: number[]; true_density: number };
type Validation = {
  zenodo_lofo: Record<string, number>;
  riga_external: Record<string, number>;
};
type TrajectoryBatch = {
  batch: number;
  tensile_mpa: number;
  points: { t: number; force_kn: number; speed_rpm: number; fill_mm: number; ejection_n: number }[];
};

const COLORS = ["#2dd4bf", "#38bdf8", "#fbbf24"];

export function CompressionLab({
  curves,
  validation,
  forceGrid,
  trajectories,
}: {
  curves: Record<string, Curve>;
  validation: Validation;
  forceGrid: Record<string, number>[];
  trajectories: { code: number; batches: TrajectoryBatch[] } | Record<string, never>;
}) {
  const names = Object.keys(curves);
  const [selected, setSelected] = useState(names[0]);
  const curve = curves[selected];

  const curveData = useMemo(() => {
    const pressure = curve.pressure_mpa;
    const relative = curve.density_g_cm3.map((density) => density / curve.true_density);
    const mask = pressure.map((p, index) => p > 0.5 && relative[index] > 0.02 && relative[index] < 0.995);
    const x = pressure.filter((_, index) => mask[index]);
    const y = relative.filter((_, index) => mask[index]);
    const heckel = y.map((value) => Math.log(1 / (1 - value)));
    const n = x.length;
    const meanX = x.reduce((sum, value) => sum + value, 0) / n;
    const meanY = heckel.reduce((sum, value) => sum + value, 0) / n;
    const numerator = x.reduce((sum, value, index) => sum + (value - meanX) * (heckel[index] - meanY), 0);
    const denominator = x.reduce((sum, value) => sum + (value - meanX) ** 2, 0);
    const slope = numerator / denominator;
    const intercept = meanY - slope * meanX;
    return x.map((pressureValue, index) => ({
      pressure: Number(pressureValue.toFixed(2)),
      observed: Number(y[index].toFixed(4)),
      fitted: Number((1 - Math.exp(-(slope * pressureValue + intercept))).toFixed(4)),
    }));
  }, [curve]);

  const trajectoryData = useMemo(() => {
    const batches = "batches" in trajectories ? trajectories.batches : [];
    if (!batches.length) return { data: [], series: [] as { key: string; label: string; color: string }[] };
    const points = Array.from({ length: 101 }, (_, index) => {
      const row: Record<string, number> = { time: index };
      batches.forEach((batch, batchIndex) => {
        const start = batch.points[0]?.t ?? 0;
        const end = batch.points[batch.points.length - 1]?.t ?? 1;
        const target = start + ((end - start) * index) / 100;
        let nearest = batch.points[0];
        for (const point of batch.points) {
          if (Math.abs(point.t - target) < Math.abs(nearest.t - target)) nearest = point;
        }
        row[`batch_${batchIndex}`] = nearest?.force_kn ?? 0;
      });
      return row;
    });
    return {
      data: points,
      series: batches.map((batch, index) => ({
        key: `batch_${index}`,
        label: `Batch ${batch.batch} · ${batch.tensile_mpa.toFixed(2)} MPa`,
        color: COLORS[index % COLORS.length],
      })),
    };
  }, [trajectories]);

  return (
    <div className="space-y-5">
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[
          ["Density R²", validation.zenodo_lofo.relative_density_r2, "LOFO · 13 formulations"],
          ["Tensile R²", validation.zenodo_lofo.tensile_r2, `MAE ${validation.zenodo_lofo.tensile_mae_mpa?.toFixed(2)} MPa`],
          ["Riga tensile rank", validation.riga_external.tensile_spearman, `MAE ${validation.riga_external.tensile_mae_mpa?.toFixed(1)} MPa`],
          ["Riga hardness rank", validation.riga_external.hardness_spearman, `MAE ${validation.riga_external.hardness_mae_n?.toFixed(0)} N`],
        ].map(([label, value, note]) => (
          <div key={String(label)} className="panel p-5">
            <div className="metric-label">{label}</div>
            <div className="metric-value mt-2 text-white">{Number(value).toFixed(2)}</div>
            <div className="metric-note mt-1">{note}</div>
          </div>
        ))}
      </div>

      <div className="grid gap-5 xl:grid-cols-[1.15fr_0.85fr]">
        <div className="panel p-5">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <div className="eyebrow">Density–pressure</div>
              <h2 className="display mt-1 text-lg font-bold text-white">Experiment vs Heckel fit</h2>
              <p className="mt-1 max-w-xl text-[11px] leading-relaxed text-muted">
                Points are public measurements from the Zenodo excipient characterisation. The line is a local
                Heckel fit to the selected curve. The mixture-rule cross-validation is reported on the models page.
              </p>
            </div>
            <select
              value={selected}
              onChange={(event) => setSelected(event.target.value)}
              className="rounded-xl border border-line bg-panel px-3 py-2 text-[11px] text-mutedstrong outline-none focus:border-teal/40"
            >
              {names.map((name) => (
                <option key={name} value={name}>
                  {name}
                </option>
              ))}
            </select>
          </div>
          <div className="mt-3 flex flex-wrap gap-2">
            <Badge variant="real">real experiment</Badge>
            <span className="pill">true density {curve.true_density.toFixed(3)} g/cm³</span>
            <span className="pill">{curveData.length} fitted points</span>
          </div>
          <CurveChart data={curveData} height={340} />
        </div>

        <div className="panel p-5">
          <div className="eyebrow">Virtual tablet</div>
          <h2 className="display mt-1 text-lg font-bold text-white">Force sweep</h2>
          <p className="mt-1 text-[11px] leading-relaxed text-muted">
            Current default formulation. The target hardness band is 50–100 N; capping is a heuristic index.
          </p>
          <div className="mt-3 grid grid-cols-2 gap-2">
            {[
              ["Porosity", forceGrid[10]?.porosity?.toFixed(3), "text-cyan"],
              ["Tensile", forceGrid[10]?.tensile_mpa?.toFixed(2), "text-teal"],
              ["Q30", forceGrid[10]?.dissolution_q30_pct?.toFixed(0), "text-violet"],
              ["Capping", forceGrid[10]?.capping_risk?.toFixed(2), "text-amber"],
            ].map(([label, value, color]) => (
              <div key={String(label)} className="rounded-xl border border-line/70 bg-white/[0.02] p-3">
                <div className="metric-label">{label}</div>
                <div className={cn("mono mt-1 text-sm", color)}>{value ?? "—"}</div>
              </div>
            ))}
          </div>
          <LineChartBlock
            data={forceGrid}
            xKey="force_kn"
            series={[{ key: "hardness_n", label: "Hardness (N)", color: "#2dd4bf" }]}
            height={220}
            xLabel="Force (kN)"
            yLabel="N / index"
            reference={[{ y: 50, label: "50 N", color: "#fbbf24" }]}
          />
        </div>
      </div>

      <div className="panel p-5">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <div className="eyebrow">Production fingerprint</div>
            <h2 className="display mt-1 text-lg font-bold text-white">Three real batches, normalised time</h2>
            <p className="mt-1 max-w-2xl text-[11px] leading-relaxed text-muted">
              Main compression force from the Lek 10-second trajectories. The batches are the 10th, 50th and
              90th percentile of tensile strength within product code 1. Time is normalised because batch lengths differ.
            </p>
          </div>
          <Badge variant="real">real production</Badge>
        </div>
        {trajectoryData.data.length ? (
          <LineChartBlock
            data={trajectoryData.data}
            xKey="time"
            series={trajectoryData.series}
            height={300}
            xLabel="Normalised batch time (%)"
            yLabel="Main force (kN)"
          />
        ) : (
          <div className="mt-4 rounded-xl border border-dashed border-line p-6 text-center text-xs text-muted">
            Trajectory payload unavailable.
          </div>
        )}
      </div>
    </div>
  );
}
