"use client";

import { useMemo, useState } from "react";
import { Download, RotateCcw, SlidersHorizontal } from "lucide-react";

import { DonutChartBlock } from "@/components/charts/donut-chart";
import { LineChartBlock } from "@/components/charts/line-chart";
import { RadarChartBlock } from "@/components/charts/radar-chart";
import { Badge } from "@/components/ui/badge";
import {
  DEFAULT_FORMULATION,
  DEFAULT_PROCESS,
  type Calibration,
  type Formulation,
  type Process,
  forceSweep,
  mcsClass,
  normalizeFormulation,
  simulate,
  simulateBand,
} from "@/lib/simulator";
import { clamp } from "@/lib/utils";

const SLIDERS: { key: keyof Formulation; label: string; min: number; max: number; step: number; hint: string }[] = [
  { key: "api", label: "API fraction", min: 0.1, max: 0.4, step: 0.01, hint: "Paracetamol model API" },
  { key: "mcc", label: "MCC", min: 0.05, max: 0.6, step: 0.01, hint: "Plastic binder" },
  { key: "lactose", label: "Lactose", min: 0.02, max: 0.5, step: 0.01, hint: "Brittle filler" },
  { key: "dcpd", label: "DCPD", min: 0, max: 0.3, step: 0.01, hint: "Brittle calcium phosphate" },
  { key: "ccs", label: "Croscarmellose", min: 0.005, max: 0.05, step: 0.001, hint: "Superdisintegrant" },
  { key: "mgst", label: "Mg stearate", min: 0.0025, max: 0.02, step: 0.0005, hint: "Hydrophobic lubricant" },
  { key: "silica", label: "Colloidal silica", min: 0, max: 0.01, step: 0.001, hint: "Glidant" },
];

function Kpi({
  label,
  value,
  unit,
  band,
  tone = "teal",
}: {
  label: string;
  value: string;
  unit: string;
  band: string;
  tone?: "teal" | "amber" | "rose";
}) {
  const accent = {
    teal: "text-teal",
    amber: "text-amber",
    rose: "text-rose",
  }[tone];
  return (
    <div className="panel-flat p-3.5">
      <div className="metric-label">{label}</div>
      <div className="mt-1.5 flex items-baseline gap-1">
        <span className={`display text-2xl font-bold ${accent}`}>{value}</span>
        <span className="text-[10px] text-muted">{unit}</span>
      </div>
      <div className="mono mt-1 text-[10px] text-muted">90% {band}</div>
    </div>
  );
}

export function FormulationStudio({ calibration }: { calibration: Calibration }) {
  const [formulation, setFormulation] = useState<Formulation>(DEFAULT_FORMULATION);
  const [process, setProcess] = useState<Process>(DEFAULT_PROCESS);

  const normalized = useMemo(() => normalizeFormulation(formulation), [formulation]);
  const result = useMemo(() => simulate(formulation, process, calibration), [formulation, process, calibration]);
  const band = useMemo(
    () => simulateBand(formulation, process, calibration),
    [formulation, process, calibration],
  );
  const sweep = useMemo(
    () => forceSweep(formulation, process, calibration),
    [formulation, process, calibration],
  );
  const mcs = mcsClass(formulation, result);
  const composition = [
    { name: "API", value: normalized.api },
    { name: "MCC", value: normalized.mcc },
    { name: "Lactose", value: normalized.lactose },
    { name: "DCPD", value: normalized.dcpd },
    { name: "CCS", value: normalized.ccs },
    { name: "MgSt", value: normalized.mgst },
    { name: "Silica", value: normalized.silica },
  ].filter((item) => item.value > 0.0001);

  const radar = [
    { axis: "Hardness", value: clamp(result.hardness, 0, 100), target: 80 },
    { axis: "Low friability", value: clamp(100 - result.friability * 100, 0, 100), target: 90 },
    { axis: "Fast DT", value: clamp(100 - result.disintegration / 9, 0, 100), target: 85 },
    { axis: "Q30", value: result.q30, target: 90 },
    { axis: "Low capping", value: clamp(100 - result.cappingRisk * 100, 0, 100), target: 90 },
  ];

  const downloadRecord = () => {
    const record = {
      generated_at: new Date().toISOString(),
      type: "research_batch_record",
      disclaimer: "Research use only. Not a GMP batch record.",
      formulation: normalized,
      process,
      prediction: result,
      uncertainty_90: band,
      mcs,
      model: "direct-compression simulator v1 (TypeScript port)",
    };
    const blob = new Blob([JSON.stringify(record, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "pharma-intel-virtual-batch.json";
    anchor.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="grid gap-5 xl:grid-cols-[380px_minmax(0,1fr)]">
      <div className="panel p-5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <SlidersHorizontal className="h-4 w-4 text-teal" />
            <h2 className="display text-sm font-semibold text-white">Controls</h2>
          </div>
          <button
            type="button"
            onClick={() => {
              setFormulation(DEFAULT_FORMULATION);
              setProcess(DEFAULT_PROCESS);
            }}
            className="flex items-center gap-1.5 rounded-lg border border-line px-2 py-1 text-[10px] text-muted transition hover:border-teal/30 hover:text-white"
          >
            <RotateCcw className="h-3 w-3" />
            Reset
          </button>
        </div>
        <p className="mt-1 text-[11px] leading-relaxed text-muted">
          Fractions are normalised to 100% in the simulator. The default is a virtual 300 mg, 9 mm tablet.
        </p>

        <div className="mt-5 space-y-4">
          {SLIDERS.map((slider) => (
            <label key={slider.key} className="block">
              <div className="flex items-baseline justify-between gap-2">
                <span className="text-[11px] font-semibold text-mutedstrong">{slider.label}</span>
                <span className="mono text-[11px] text-teal">{formulation[slider.key].toFixed(4)}</span>
              </div>
              <input
                type="range"
                min={slider.min}
                max={slider.max}
                step={slider.step}
                value={formulation[slider.key]}
                onChange={(event) =>
                  setFormulation((current) => ({ ...current, [slider.key]: Number(event.target.value) }))
                }
                className="range mt-2"
              />
              <div className="mt-1 text-[10px] text-muted/80">{slider.hint}</div>
            </label>
          ))}
        </div>

        <div className="hairline my-5" />
        <h3 className="display text-xs font-semibold uppercase tracking-[0.12em] text-muted">Process</h3>
        <div className="mt-4 space-y-4">
          {[
            { key: "force" as const, label: "Main force", unit: "kN", min: 5, max: 30, step: 0.5 },
            { key: "speed" as const, label: "Turret speed", unit: "rpm", min: 20, max: 80, step: 1 },
            { key: "dwell" as const, label: "Dwell time", unit: "ms", min: 10, max: 80, step: 1 },
          ].map((item) => (
            <label key={item.key} className="block">
              <div className="flex items-baseline justify-between gap-2">
                <span className="text-[11px] font-semibold text-mutedstrong">{item.label}</span>
                <span className="mono text-[11px] text-cyan">
                  {process[item.key].toFixed(item.step < 1 ? 1 : 0)} {item.unit}
                </span>
              </div>
              <input
                type="range"
                min={item.min}
                max={item.max}
                step={item.step}
                value={process[item.key]}
                onChange={(event) =>
                  setProcess((current) => ({ ...current, [item.key]: Number(event.target.value) }))
                }
                className="range mt-2"
              />
            </label>
          ))}
        </div>

        <button
          type="button"
          onClick={downloadRecord}
          className="mt-5 flex w-full items-center justify-center gap-2 rounded-xl border border-teal/30 bg-teal/[0.08] px-3 py-2.5 text-[11px] font-semibold text-teal transition hover:bg-teal/[0.14]"
        >
          <Download className="h-3.5 w-3.5" />
          Download research batch record
        </button>
      </div>

      <div className="space-y-5">
        <div className="panel p-5">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div>
              <div className="eyebrow">Live prediction</div>
              <h2 className="display mt-1 text-xl font-bold text-white">Quality profile</h2>
              <p className="mt-1 text-[11px] text-muted">
                Deterministic simulator with a 90% process-variability band. Not a validated product.
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              <Badge variant="simulated">Simulated</Badge>
              <Badge variant="benchmark">MCS {mcs.split("·")[0].trim()}</Badge>
            </div>
          </div>
          <div className="mt-4 grid grid-cols-2 gap-2.5 sm:grid-cols-3">
            <Kpi label="Hardness" value={result.hardness.toFixed(0)} unit="N" band={`${band.hardness.p05.toFixed(0)}–${band.hardness.p95.toFixed(0)} N`} />
            <Kpi label="Friability" value={result.friability.toFixed(2)} unit="%" band={`${band.friability.p05.toFixed(2)}–${band.friability.p95.toFixed(2)} %`} />
            <Kpi label="Disintegration" value={result.disintegration.toFixed(0)} unit="s" band={`${band.disintegration.p05.toFixed(0)}–${band.disintegration.p95.toFixed(0)} s`} />
            <Kpi label="Q30" value={result.q30.toFixed(0)} unit="%" band={`${band.q30.p05.toFixed(0)}–${band.q30.p95.toFixed(0)} %`} tone="teal" />
            <Kpi label="Weight RSD" value={result.weightRsd.toFixed(2)} unit="%" band={`${band.weightRsd.p05.toFixed(2)}–${band.weightRsd.p95.toFixed(2)} %`} tone="amber" />
            <Kpi label="Capping risk" value={result.cappingRisk.toFixed(2)} unit="0–1" band="heuristic index" tone={result.cappingRisk > 0.5 ? "rose" : "teal"} />
          </div>
          <div className="mt-4 rounded-xl border border-amber/15 bg-amber/[0.04] px-3 py-2 text-[11px] leading-relaxed text-amber/90">
            {mcs} · API and lactose parameters are literature anchors, not fitted values. The virtual tablet is
            outside the experimental calibration space.
          </div>
        </div>

        <div className="grid gap-5 lg:grid-cols-2">
          <div className="panel p-4">
            <div className="mb-2 flex items-center justify-between">
              <h3 className="display text-[13px] font-semibold text-white">Normalised quality profile</h3>
              <span className="text-[10px] text-muted">target = dashed</span>
            </div>
            <RadarChartBlock data={radar} height={260} />
          </div>
          <div className="panel p-4">
            <div className="mb-2 flex items-center justify-between">
              <h3 className="display text-[13px] font-semibold text-white">Mass balance</h3>
              <span className="mono text-[10px] text-muted">{result.trueDensity.toFixed(3)} g/cm³</span>
            </div>
            <DonutChartBlock data={composition} height={260} label="100%" />
          </div>
        </div>

        <div className="grid gap-5 lg:grid-cols-2">
          <div className="panel p-4">
            <h3 className="display text-[13px] font-semibold text-white">Hardness vs force</h3>
            <p className="mb-2 mt-1 text-[10px] text-muted">Current formulation · 5–30 kN</p>
            <LineChartBlock
              data={sweep}
              xKey="force"
              series={[{ key: "hardness", label: "Hardness (N)", color: "#2dd4bf" }]}
              height={240}
              xLabel="Force (kN)"
              yLabel="N"
              reference={[
                { y: 50, label: "min", color: "#fbbf24" },
                { y: 100, label: "max", color: "#fb7185" },
              ]}
            />
          </div>
          <div className="panel p-4">
            <h3 className="display text-[13px] font-semibold text-white">Q30 and friability</h3>
            <p className="mb-2 mt-1 text-[10px] text-muted">Current formulation · 5–30 kN</p>
            <LineChartBlock
              data={sweep}
              xKey="force"
              series={[
                { key: "q30", label: "Q30 (%)", color: "#38bdf8" },
                { key: "friability", label: "Friability (%)", color: "#fbbf24" },
              ]}
              height={240}
              xLabel="Force (kN)"
              yLabel="%"
            />
          </div>
        </div>
      </div>
    </div>
  );
}
