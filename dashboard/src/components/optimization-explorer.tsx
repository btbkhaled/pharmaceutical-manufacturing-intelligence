"use client";

import { useMemo, useState } from "react";

import { ParallelCoordinates } from "@/components/charts/parallel-coordinates";
import { ScatterChartBlock } from "@/components/charts/scatter-chart";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

type Trial = {
  trial: number;
  hardness_n: number;
  friability_pct: number;
  disintegration_s: number;
  dissolution_q30_pct: number;
  force_kn: number;
  mcc: number;
  lactose: number;
  dcpd: number;
  ccs: number;
  mgst: number;
  speed_rpm: number;
  dwell_ms: number;
  violation: number;
};
type Robust = {
  trial: number;
  mcc: number;
  lactose: number;
  dcpd: number;
  ccs: number;
  mgst: number;
  force_kn: number;
  speed_rpm: number;
  dwell_ms: number;
  hardness_mean: number;
  hardness_sd: number;
  friability_mean: number;
  disintegration_mean: number;
  dissolution_mean: number;
  capping_mean: number;
  robust_score: number;
};

export function OptimizationExplorer({
  trials,
  pareto,
  robust,
  recommended,
}: {
  trials: Trial[];
  pareto: Trial[];
  robust: Robust[];
  recommended: Trial[];
}) {
  const [wh, setWh] = useState(0.4);
  const [wf, setWf] = useState(0.25);
  const [wd, setWd] = useState(0.2);
  const [wq, setWq] = useState(0.15);
  const [feasibleOnly, setFeasibleOnly] = useState(false);

  const scored = useMemo(() => {
    const total = wh + wf + wd + wq || 1;
    return trials
      .filter((row) => (feasibleOnly ? row.violation <= 1e-6 : true))
      .map((row) => ({
        ...row,
        score:
          (wh / total) * (row.hardness_n / 100) -
          (wf / total) * row.friability_pct -
          (wd / total) * (row.disintegration_s / 900) +
          (wq / total) * (row.dissolution_q30_pct / 100),
      }))
      .sort((a, b) => b.score - a.score)
      .slice(0, 8);
  }, [trials, feasibleOnly, wh, wf, wd, wq]);

  const scatterData = (feasibleOnly ? pareto.filter((row) => row.violation <= 1e-6) : pareto).slice(0, 500);

  return (
    <div className="space-y-5">
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[
          ["Trials", "4,000", "five-objective NSGA-II"],
          ["Pareto points", "2,544", "non-dominated"],
          ["Feasible Pareto", "10", "under the illustrative QTPP"],
          ["Hardness target", "50–100 N", "friability ≤ 1%, DT ≤ 900 s"],
        ].map(([label, value, note]) => (
          <div key={label} className="panel p-5">
            <div className="metric-label">{label}</div>
            <div className="metric-value mt-2 text-white">{value}</div>
            <div className="metric-note mt-1">{note}</div>
          </div>
        ))}
      </div>

      <div className="panel p-5">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <div className="eyebrow">Pareto landscape</div>
            <h2 className="display mt-1 text-lg font-bold text-white">Hardness vs friability</h2>
            <p className="mt-1 max-w-2xl text-[11px] leading-relaxed text-muted">
              Colour is disintegration time; size is Q30. The feasible set is deliberately narrow. Hover for the
              formulation and process settings.
            </p>
          </div>
          <button
            type="button"
            onClick={() => setFeasibleOnly((value) => !value)}
            className={cn(
              "rounded-lg border px-3 py-2 text-[10px] font-semibold transition",
              feasibleOnly
                ? "border-teal/30 bg-teal/[0.08] text-teal"
                : "border-line text-muted hover:text-white",
            )}
          >
            {feasibleOnly ? "Feasible only" : "All Pareto"}
          </button>
        </div>
        <ScatterChartBlock
          data={scatterData}
          xKey="hardness_n"
          yKey="friability_pct"
          xLabel="Hardness (N)"
          yLabel="Friability (%)"
          colorKey="disintegration_s"
          sizeKey="dissolution_q30_pct"
          xRefs={[50, 100]}
          yRefs={[1]}
          height={360}
        />
      </div>

      <div className="grid gap-5 xl:grid-cols-[1fr_1.1fr]">
        <div className="panel p-5">
          <div className="eyebrow">Re-rank</div>
          <h2 className="display mt-1 text-lg font-bold text-white">Your priorities change the answer</h2>
          <p className="mt-1 text-[11px] text-muted">Weights are normalised. The table shows the top 8 feasible trials in the sampled set.</p>
          <div className="mt-4 space-y-3">
            {[
              ["Hardness", wh, setWh],
              ["Friability", wf, setWf],
              ["Disintegration", wd, setWd],
              ["Q30", wq, setWq],
            ].map(([label, value, setter]) => (
              <label key={String(label)} className="block">
                <div className="flex items-center justify-between text-[11px]">
                  <span className="text-mutedstrong">{String(label)}</span>
                  <span className="mono text-teal">{Number(value).toFixed(2)}</span>
                </div>
                <input
                  type="range"
                  min={0}
                  max={1}
                  step={0.05}
                  value={Number(value)}
                  onChange={(event) => (setter as (value: number) => void)(Number(event.target.value))}
                  className="range mt-2"
                />
              </label>
            ))}
          </div>
          <div className="mt-4 overflow-x-auto scrollbar-thin">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Trial</th>
                  <th>Hardness</th>
                  <th>Friability</th>
                  <th>DT</th>
                  <th>Q30</th>
                  <th>Force</th>
                  <th>Score</th>
                </tr>
              </thead>
              <tbody>
                {scored.map((row) => (
                  <tr key={row.trial}>
                    <td className="num text-muted">{row.trial}</td>
                    <td className="num">{row.hardness_n.toFixed(1)}</td>
                    <td className="num">{row.friability_pct.toFixed(2)}</td>
                    <td className="num">{row.disintegration_s.toFixed(0)}</td>
                    <td className="num">{row.dissolution_q30_pct.toFixed(0)}</td>
                    <td className="num">{row.force_kn.toFixed(1)}</td>
                    <td className="num text-teal">{row.score.toFixed(3)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="panel p-5">
          <div className="eyebrow">Recommended</div>
          <h2 className="display mt-1 text-lg font-bold text-white">Default weighted candidates</h2>
          <p className="mt-1 text-[11px] text-muted">The default score rewards hardness and Q30 and penalises friability and DT.</p>
          <div className="mt-3 overflow-x-auto scrollbar-thin">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Trial</th>
                  <th>MCC</th>
                  <th>Lactose</th>
                  <th>Force</th>
                  <th>Hardness</th>
                  <th>Friability</th>
                  <th>DT</th>
                  <th>Q30</th>
                </tr>
              </thead>
              <tbody>
                {recommended.slice(0, 6).map((row) => (
                  <tr key={row.trial}>
                    <td className="num text-muted">{row.trial}</td>
                    <td className="num">{(row.mcc * 100).toFixed(1)}%</td>
                    <td className="num">{(row.lactose * 100).toFixed(1)}%</td>
                    <td className="num">{row.force_kn.toFixed(1)}</td>
                    <td className="num text-teal">{row.hardness_n.toFixed(1)}</td>
                    <td className="num">{row.friability_pct.toFixed(2)}</td>
                    <td className="num">{row.disintegration_s.toFixed(0)}</td>
                    <td className="num">{row.dissolution_q30_pct.toFixed(0)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div className="panel p-5">
        <div className="flex items-start justify-between gap-3">
          <div>
            <div className="eyebrow">Robustness</div>
            <h2 className="display mt-1 text-lg font-bold text-white">The best mean is not always the best candidate</h2>
            <p className="mt-1 max-w-2xl text-[11px] leading-relaxed text-muted">
              Top candidates re-simulated with 100 Monte Carlo perturbations (force ±5%, speed ±10%, dwell ±10%,
              MgSt variability). Robustness is a separate decision criterion.
            </p>
          </div>
          <Badge variant="simulated">in silico</Badge>
        </div>
        <div className="mt-3 overflow-x-auto scrollbar-thin">
          <table className="data-table">
            <thead>
              <tr>
                <th>Trial</th>
                <th>Hardness mean</th>
                <th>SD</th>
                <th>Friability</th>
                <th>DT</th>
                <th>Q30</th>
                <th>Capping</th>
                <th>Robust score</th>
              </tr>
            </thead>
            <tbody>
              {robust.map((row) => (
                <tr key={row.trial}>
                  <td className="num text-muted">{row.trial}</td>
                  <td className="num text-teal">{row.hardness_mean.toFixed(1)}</td>
                  <td className="num">{row.hardness_sd.toFixed(1)}</td>
                  <td className="num">{row.friability_mean.toFixed(2)}</td>
                  <td className="num">{row.disintegration_mean.toFixed(0)}</td>
                  <td className="num">{row.dissolution_mean.toFixed(0)}</td>
                  <td className="num">{row.capping_mean.toFixed(2)}</td>
                  <td className="num text-violet">{row.robust_score.toFixed(3)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="panel p-5">
        <div className="eyebrow">Trade-off geometry</div>
        <h2 className="display mt-1 text-lg font-bold text-white">Parallel coordinates</h2>
        <p className="mt-1 text-[11px] text-muted">Top robust candidates across hardness, friability, DT, Q30, force, MCC and MgSt.</p>
        <ParallelCoordinates
          data={robust.slice(0, 10).map((row) => ({
            ...row,
            hardness_n: row.hardness_mean,
            friability_pct: row.friability_mean,
            disintegration_s: row.disintegration_mean,
            dissolution_q30_pct: row.dissolution_mean,
          }))}
          dimensions={[
            { key: "hardness_n", label: "Hardness" },
            { key: "friability_pct", label: "Friability" },
            { key: "disintegration_s", label: "DT" },
            { key: "dissolution_q30_pct", label: "Q30" },
            { key: "force_kn", label: "Force" },
            { key: "mcc", label: "MCC" },
            { key: "mgst", label: "MgSt" },
          ]}
          colorKey="hardness_n"
          height={340}
        />
      </div>
    </div>
  );
}
