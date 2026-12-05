"use client";

import { useMemo, useState } from "react";

import { BarChartBlock } from "@/components/charts/bar-chart";
import { IntervalChart } from "@/components/charts/interval-chart";
import { LineChartBlock } from "@/components/charts/line-chart";
import { RocChart } from "@/components/charts/roc-chart";
import { ScatterChartBlock } from "@/components/charts/scatter-chart";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

type LeaderboardRow = {
  family: string;
  target: string;
  label: string;
  model: string;
  mae: number;
  mae_ci_low: number;
  mae_ci_high: number;
  r2: number;
  r2_ci_low?: number;
  r2_ci_high?: number;
  spearman: number | null;
  baseline_mae: number;
  best: boolean;
};
type Prediction = {
  target: string;
  model: string;
  observed: number;
  predicted: number;
  group?: string;
  batch?: number;
};
type IntervalPoint = {
  batch: number;
  observed: number;
  predicted: number;
  lower: number;
  upper: number;
  width: number;
  covered: boolean;
};

export function ModelsExplorer({
  leaderboard,
  lekPredictions,
  fdtPredictions,
  intervals,
  intervalPoints,
  classifiers,
}: {
  leaderboard: LeaderboardRow[];
  lekPredictions: Prediction[];
  fdtPredictions: Prediction[];
  intervals: Record<string, number | string>;
  intervalPoints: IntervalPoint[];
  classifiers: { endpoints: Record<string, { metrics: Record<string, number>; roc: { fpr: number; tpr: number }[] }> };
}) {
  const [family, setFamily] = useState<"Lek" | "FDT">("Lek");
  const targets = useMemo(
    () => Array.from(new Set(leaderboard.filter((row) => row.family === family).map((row) => row.target))),
    [family, leaderboard],
  );
  const [target, setTarget] = useState(targets[0]);
  const rows = leaderboard.filter((row) => row.family === family && row.target === target);
  const best = rows.find((row) => row.best);
  const predictions = family === "Lek" ? lekPredictions : fdtPredictions;
  const parity = predictions.filter((point) => point.target === target && point.model === best?.model);
  const chartRows = rows.map((row) => ({
    model: row.model === "dummy" ? "mean baseline" : row.model,
    mae: row.mae,
    ci: row.mae_ci_high - row.mae,
  }));

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center gap-2">
        {(["Lek", "FDT"] as const).map((item) => (
          <button
            key={item}
            type="button"
            onClick={() => {
              setFamily(item);
              const first = leaderboard.find((row) => row.family === item)?.target;
              if (first) setTarget(first);
            }}
            className={cn(
              "rounded-xl border px-3 py-2 text-[11px] font-semibold transition",
              family === item
                ? "border-teal/30 bg-teal/[0.10] text-teal"
                : "border-line bg-white/[0.02] text-muted hover:text-white",
            )}
          >
            {item === "Lek" ? "Production · Lek" : "Formulations · FDT"}
          </button>
        ))}
        <div className="ml-auto flex flex-wrap gap-2">
          {targets.map((item) => (
            <button
              key={item}
              type="button"
              onClick={() => setTarget(item)}
              className={cn(
                "rounded-lg border px-2.5 py-1.5 text-[10px] transition",
                target === item
                  ? "border-cyan/30 bg-cyan/[0.08] text-cyan"
                  : "border-line text-muted hover:text-white",
              )}
            >
              {leaderboard.find((row) => row.target === item)?.label ?? item}
            </button>
          ))}
        </div>
      </div>

      <div className="grid gap-5 xl:grid-cols-[1.05fr_0.95fr]">
        <div className="panel p-5">
          <div className="flex items-start justify-between gap-3">
            <div>
              <div className="eyebrow">Model comparison</div>
              <h2 className="display mt-1 text-lg font-bold text-white">MAE with bootstrap 95% CI</h2>
              <p className="mt-1 text-[11px] text-muted">
                {family === "Lek" ? "Forward-in-time 70/30 holdout, 302 test batches." : "5-fold GroupKFold by API, 1,982 formulations."}
              </p>
            </div>
            {best ? <Badge variant="real">best: {best.model.toUpperCase()}</Badge> : null}
          </div>
          <BarChartBlock
            data={chartRows}
            xKey="model"
            series={[{ key: "mae", label: "MAE", color: "#38bdf8" }]}
            height={280}
            horizontal
            xLabel="MAE"
          />
          <div className="mt-2 grid gap-2 sm:grid-cols-3">
            <div className="rounded-xl border border-line/70 bg-white/[0.02] p-3">
              <div className="metric-label">Best MAE</div>
              <div className="mono mt-1 text-sm text-teal">{best?.mae?.toFixed(3) ?? "—"}</div>
            </div>
            <div className="rounded-xl border border-line/70 bg-white/[0.02] p-3">
              <div className="metric-label">Baseline MAE</div>
              <div className="mono mt-1 text-sm text-mutedstrong">{best?.baseline_mae?.toFixed(3) ?? "—"}</div>
            </div>
            <div className="rounded-xl border border-line/70 bg-white/[0.02] p-3">
              <div className="metric-label">R²</div>
              <div className={cn("mono mt-1 text-sm", (best?.r2 ?? 0) > 0 ? "text-teal" : "text-rose")}>
                {best?.r2?.toFixed(2) ?? "—"}
              </div>
            </div>
          </div>
        </div>

        <div className="panel p-5">
          <div className="eyebrow">Parity</div>
          <h2 className="display mt-1 text-lg font-bold text-white">Observed vs predicted</h2>
          <p className="mt-1 text-[11px] text-muted">
            {best?.model === "dummy"
              ? "The best model is the mean baseline. A flat parity plot is the honest result."
              : `${best?.model?.toUpperCase()} on the held-out set. Dashed line = identity.`}
          </p>
          {parity.length ? (
            <ScatterChartBlock
              data={parity.map((point) => ({
                observed: point.observed,
                predicted: point.predicted,
                group: point.group ?? "test",
              }))}
              xKey="observed"
              yKey="predicted"
              xLabel="Observed"
              yLabel="Predicted"
              height={300}
              identity
            />
          ) : (
            <div className="mt-4 rounded-xl border border-dashed border-line p-6 text-center text-xs text-muted">
              No parity points for this selection.
            </div>
          )}
          <div className="mt-2 text-[10px] text-muted">
            {family === "Lek" ? "The model is trained on the earlier period and tested on later batches." : "No formulation from a held-out API appears in training."}
          </div>
        </div>
      </div>

      <div className="grid gap-5 xl:grid-cols-2">
        <div className="panel p-5">
          <div className="flex items-start justify-between gap-3">
            <div>
              <div className="eyebrow">Uncertainty</div>
              <h2 className="display mt-1 text-lg font-bold text-white">90% conformal interval</h2>
              <p className="mt-1 text-[11px] text-muted">
                Lek tensile strength · 5-fold cross-conformal on the training period.
              </p>
            </div>
            <Badge variant="benchmark">{(Number(intervals.coverage) * 100).toFixed(1)}% coverage</Badge>
          </div>
          {intervalPoints.length ? (
            <IntervalChart
              data={intervalPoints.map((point) => ({ ...point, band: point.upper - point.lower }))}
              height={300}
            />
          ) : null}
          <div className="mt-2 grid grid-cols-2 gap-2 text-[11px] text-muted">
            <span>q90 residual: <b className="mono text-mutedstrong">{Number(intervals.q90_abs_residual).toFixed(3)} MPa</b></span>
            <span>mean width: <b className="mono text-mutedstrong">{Number(intervals.mean_width_mpa).toFixed(2)} MPa</b></span>
          </div>
        </div>

        <div className="panel p-5">
          <div className="eyebrow">Proxy risk</div>
          <h2 className="display mt-1 text-lg font-bold text-white">ROC curves, not OOS claims</h2>
          <p className="mt-1 text-[11px] text-muted">
            Proxy endpoints: low tensile (10th percentile) and high weight RSD (90th percentile). No real OOS
            event exists in the released-batch dataset.
          </p>
          <RocChart
            curves={Object.entries(classifiers.endpoints).map(([name, value]) => ({
              name: name.replaceAll("_", " "),
              data: value.roc,
            }))}
            height={280}
          />
          <div className="mt-2 grid grid-cols-2 gap-2">
            {Object.entries(classifiers.endpoints).map(([name, value]) => (
              <div key={name} className="rounded-lg border border-line/70 bg-white/[0.02] p-2">
                <div className="metric-label">{name.replaceAll("_", " ")}</div>
                <div className="mono mt-1 text-sm text-white">AUROC {value.metrics.auroc.toFixed(2)}</div>
                <div className="text-[10px] text-muted">AUPRC {value.metrics.auprc.toFixed(2)} · Brier {value.metrics.brier.toFixed(2)}</div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="panel overflow-x-auto p-1 scrollbar-thin">
        <table className="data-table">
          <thead>
            <tr>
              <th>Model</th>
              <th>MAE (95% CI)</th>
              <th>R² (95% CI)</th>
              <th>Spearman</th>
              <th>Baseline</th>
              <th>Verdict</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={`${row.family}-${row.target}-${row.model}`}>
                <td className="font-medium text-mutedstrong">{row.model === "dummy" ? "Mean baseline" : row.model.toUpperCase()}</td>
                <td className="num">{row.mae.toFixed(3)} [{row.mae_ci_low.toFixed(3)}, {row.mae_ci_high.toFixed(3)}]</td>
                <td className="num">{row.r2.toFixed(2)} [{row.r2_ci_low?.toFixed(2) ?? "—"}, {row.r2_ci_high?.toFixed(2) ?? "—"}]</td>
                <td className="num">{row.spearman?.toFixed(3) ?? "—"}</td>
                <td className="num">{row.baseline_mae.toFixed(3)}</td>
                <td>
                  <span className={cn("pill", row.best ? "pill-teal" : row.model === "dummy" ? "pill-amber" : "")}>
                    {row.best ? "selected" : row.model === "dummy" ? "baseline" : "comparison"}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
