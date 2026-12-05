"use client";

import { useState } from "react";

import { BarChartBlock } from "@/components/charts/bar-chart";
import { RiskHeatmap } from "@/components/charts/heatmap";
import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

type Scenario = {
  id: string;
  name: string;
  description: string;
  risk_level: string;
  max_risk: number;
  probabilities: Record<string, number>;
  risk: Record<string, number>;
  mc: Record<string, { mean: number; std: number; p05: number; p50: number; p95: number }>;
};

const CQAS = [
  ["hardness", "Hardness"],
  ["friability", "Friability"],
  ["disintegration", "DT"],
  ["dissolution", "Q30"],
  ["weight_rsd", "Weight RSD"],
  ["capping", "Capping"],
];

export function RiskExplorer({ scenarios }: { scenarios: Scenario[] }) {
  const [selectedId, setSelectedId] = useState(scenarios[0]?.id ?? "");
  const selected = scenarios.find((scenario) => scenario.id === selectedId) ?? scenarios[0];
  const sorted = [...scenarios].sort((a, b) => b.max_risk - a.max_risk);
  const probabilityData = CQAS.map(([key, label]) => ({
    cqa: label,
    probability: selected?.probabilities[key] ?? 0,
  }));

  return (
    <div className="space-y-5">
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
        {[
          ["Hardness", "50–100 N", "text-teal"],
          ["Friability", "≤ 1.0%", "text-amber"],
          ["Disintegration", "≤ 900 s", "text-cyan"],
          ["Q30", "≥ 80%", "text-violet"],
          ["Weight RSD", "≤ 2.0%", "text-mutedstrong"],
        ].map(([label, value, color]) => (
          <div key={label} className="panel p-4">
            <div className="metric-label">{label}</div>
            <div className={cn("display mt-2 text-xl font-bold", color)}>{value}</div>
          </div>
        ))}
      </div>

      <div className="panel p-5">
        <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <div className="eyebrow">Probability × severity</div>
            <h2 className="display mt-1 text-lg font-bold text-white">Nine scenarios, one risk matrix</h2>
            <p className="mt-1 max-w-2xl text-[11px] leading-relaxed text-muted">
              Model-based probabilities, not observed OOS events. Severity weights are transparent: dissolution 5,
              hardness 4, capping 4, friability 3, disintegration 3, weight/AV 2.
            </p>
          </div>
          <Badge variant="simulated">exploratory</Badge>
        </div>
        <div className="mt-4">
          <RiskHeatmap
            rows={sorted.map((scenario) => scenario.name)}
            columns={CQAS.map(([, label]) => label)}
            values={sorted.map((scenario) => CQAS.map(([key]) => scenario.probabilities[key] ?? 0))}
          />
        </div>
      </div>

      <div className="grid gap-5 xl:grid-cols-[1.05fr_0.95fr]">
        <div className="panel p-5">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <div className="eyebrow">Scenario deep dive</div>
              <h2 className="display mt-1 text-lg font-bold text-white">{selected?.name}</h2>
              <p className="mt-1 max-w-xl text-[11px] leading-relaxed text-muted">{selected?.description}</p>
            </div>
            <select
              value={selectedId}
              onChange={(event) => setSelectedId(event.target.value)}
              className="rounded-xl border border-line bg-panel px-3 py-2 text-[11px] text-mutedstrong outline-none focus:border-teal/40"
            >
              {sorted.map((scenario) => (
                <option key={scenario.id} value={scenario.id}>
                  {scenario.name}
                </option>
              ))}
            </select>
          </div>
          <div className="mt-4 grid grid-cols-2 gap-2">
            {CQAS.map(([key, label]) => {
              const block = selected?.mc[key];
              const probability = selected?.probabilities[key] ?? 0;
              return (
                <div key={key} className="rounded-xl border border-line/70 bg-white/[0.02] p-3">
                  <div className="flex items-center justify-between">
                    <span className="metric-label">{label}</span>
                    <span className={cn("pill", probability > 0.2 ? "pill-rose" : probability > 0.05 ? "pill-amber" : "pill-teal")}>
                      {probability >= 0.005 ? `${(probability * 100).toFixed(1)}%` : "·"}
                    </span>
                  </div>
                  <div className="mono mt-2 text-sm text-white">{block?.mean.toFixed(2) ?? "—"}</div>
                  <div className="mono mt-1 text-[10px] text-muted">90% {block?.p05.toFixed(2) ?? "—"}–{block?.p95.toFixed(2) ?? "—"}</div>
                </div>
              );
            })}
          </div>
        </div>

        <div className="panel p-5">
          <div className="eyebrow">Risk ranking</div>
          <h2 className="display mt-1 text-lg font-bold text-white">What to test first</h2>
          <p className="mt-1 text-[11px] text-muted">Max risk score = max(probability × severity). The ranking is a prioritisation aid, not a release decision.</p>
          <div className="mt-4">
            <BarChartBlock
              data={sorted.map((scenario) => ({ scenario: scenario.name, risk: scenario.max_risk }))}
              xKey="scenario"
              series={[{ key: "risk", label: "Max risk score", color: "#fb7185" }]}
              height={300}
              horizontal
              xLabel="Score / 20"
            />
          </div>
          <div className="mt-3 overflow-x-auto scrollbar-thin">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Scenario</th>
                  <th>Max risk</th>
                  <th>Level</th>
                  <th>P(hardness)</th>
                  <th>P(Q30)</th>
                  <th>P(capping)</th>
                </tr>
              </thead>
              <tbody>
                {sorted.map((scenario) => (
                  <tr key={scenario.id}>
                    <td className="text-mutedstrong">{scenario.name}</td>
                    <td className="num">{scenario.max_risk.toFixed(2)}</td>
                    <td>
                      <span className={cn("pill", scenario.risk_level === "high" ? "pill-rose" : scenario.risk_level === "medium" ? "pill-amber" : "pill-teal")}>
                        {scenario.risk_level}
                      </span>
                    </td>
                    <td className="num">{((scenario.probabilities.hardness ?? 0) * 100).toFixed(1)}%</td>
                    <td className="num">{((scenario.probabilities.dissolution ?? 0) * 100).toFixed(1)}%</td>
                    <td className="num">{((scenario.probabilities.capping ?? 0) * 100).toFixed(1)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div className="panel p-5">
        <div className="eyebrow">Selected scenario probabilities</div>
        <BarChartBlock
          data={probabilityData}
          xKey="cqa"
          series={[{ key: "probability", label: "P(OOS)", color: "#2dd4bf" }]}
          height={260}
          yLabel="Probability"
        />
      </div>
    </div>
  );
}
