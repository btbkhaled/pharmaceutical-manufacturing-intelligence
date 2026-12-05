import { BarChartBlock } from "@/components/charts/bar-chart";
import { LineChartBlock } from "@/components/charts/line-chart";
import { Badge } from "@/components/ui/badge";
import { ChartCard } from "@/components/ui/chart-card";
import { PageHeader } from "@/components/ui/page-header";
import { Section } from "@/components/ui/section";
import explainability from "@/data/explainability.json";
import models from "@/data/models.json";

const FEATURE_LABELS: Record<string, string> = {
  startup_tbl_fill_mean: "Startup fill",
  size: "Batch size",
  cyl_height_mean: "Cylinder height",
  startup_main_compforce_mean: "Startup force",
  srel_production_mean: "SREL production",
  main_compforce_mean: "Main force",
  starch_water: "Starch moisture",
  fom_mean: "Force mean",
  startup_tbl_fill_maxdifference: "Startup fill Δ",
  ejection_mean: "Ejection force",
  wetting_time: "Wetting time",
  exc_mannitol: "Mannitol",
  thickness_mm: "Thickness",
  exc_microcrystalline_cellulose: "MCC",
  n_excipients: "Excipients",
  xlogp: "XLogP",
  exc_sodium_croscarmellose: "CCS",
  other_fraction: "Other fraction",
  logs: "LogS",
  complexity: "Complexity",
};

function cleanFeature(feature: string) {
  const key = feature.replace("num__", "").replace("cat__", "");
  return FEATURE_LABELS[key] ?? key.replaceAll("_", " ");
}

const lekShap = ((explainability.lek_shap?.tbl_tensile ?? []) as { feature: string; mean_abs_shap: number }[])
  .slice(0, 10)
  .map((item) => ({ feature: cleanFeature(item.feature), impact: item.mean_abs_shap }));

const fdtShap = ((explainability.fdt_shap?.disintegration ?? []) as { feature: string; mean_abs_shap: number }[])
  .slice(0, 10)
  .map((item) => ({ feature: cleanFeature(item.feature), impact: item.mean_abs_shap }));

const pdpEntries = Object.entries(explainability.pdp?.features ?? {}) as [string, { x: number; y: number }[]][];

const sensitivity = explainability.sensitivity?.outputs ?? {};

export default function ExplainabilityPage() {
  return (
    <div>
      <PageHeader
        eyebrow="Explainability"
        title={
          <>
            What drives the prediction —
            <br />
            <span className="text-gradient">and does it make physical sense?</span>
          </>
        }
        description="SHAP shows model attribution, not causation. Partial dependence describes the fitted surface. Sobol indices decompose the simulator variance. The mechanistic sign checks are the guardrail."
        actions={
          <>
            <Badge variant="benchmark">SHAP</Badge>
            <Badge variant="real">mechanistic checks</Badge>
            <Badge variant="neutral">no causal claim</Badge>
          </>
        }
      />

      <div className="grid gap-5 xl:grid-cols-2">
        <ChartCard title="Lek · tensile strength" subtitle="Mean absolute SHAP over a 300-row explanation sample">
          <BarChartBlock
            data={lekShap}
            xKey="feature"
            series={[{ key: "impact", label: "Mean |SHAP| (MPa)", color: "#2dd4bf" }]}
            height={340}
            horizontal
            xLabel="MPa"
          />
        </ChartCard>
        <ChartCard title="FDT · disintegration" subtitle="Mean absolute SHAP over a 300-row explanation sample">
          <BarChartBlock
            data={fdtShap}
            xKey="feature"
            series={[{ key: "impact", label: "Mean |SHAP| (s)", color: "#38bdf8" }]}
            height={340}
            horizontal
            xLabel="seconds"
          />
        </ChartCard>
      </div>

      <Section
        kicker="Partial dependence"
        title="The fitted surface, one variable at a time"
        description="Median/modal covariates, 5th–95th percentile grid. These are descriptive curves; they do not prove a causal effect."
      >
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {pdpEntries.map(([feature, points], index) => (
            <ChartCard key={feature} title={cleanFeature(feature)} subtitle="Lek tensile strength (MPa)" delay={index * 50}>
              <LineChartBlock
                data={points}
                xKey="x"
                series={[{ key: "y", label: "Partial dependence", color: index % 2 ? "#38bdf8" : "#2dd4bf" }]}
                height={210}
                showLegend={false}
              />
            </ChartCard>
          ))}
        </div>
      </Section>

      <Section
        kicker="Global sensitivity"
        title="Sobol decomposition of the virtual tablet"
        description="First-order and total-order indices around the default ±25% window. Total order includes interactions. The simulator is not a causal model of a real press."
      >
        <div className="grid gap-5 xl:grid-cols-2">
          {(["hardness_n", "disintegration_s"] as const).map((output) => {
            const block = sensitivity[output];
            if (!block) return null;
            const data = block.first_order.map((item, index) => ({
              variable: item.variable.replaceAll("_", " "),
              first: item.value,
              total: block.total_order[index]?.value ?? 0,
            }));
            return (
              <ChartCard key={output} title={output === "hardness_n" ? "Hardness" : "Disintegration"} subtitle="Sobol first-order vs total-order index">
                <BarChartBlock
                  data={data}
                  xKey="variable"
                  series={[
                    { key: "first", label: "First order", color: "#2dd4bf" },
                    { key: "total", label: "Total order", color: "#a78bfa" },
                  ]}
                  height={300}
                  xLabel="Index"
                  horizontal
                />
              </ChartCard>
            );
          })}
        </div>
      </Section>

      <Section
        kicker="Mechanistic consistency"
        title="Change one thing. Check the sign."
        description="These are simulator perturbations around the default virtual tablet. A mismatch would be a red flag."
      >
        <div className="panel overflow-x-auto">
          <table className="data-table">
            <thead>
              <tr>
                <th>Perturbation</th>
                <th>Expected</th>
                <th>Observed</th>
                <th>Consistent</th>
              </tr>
            </thead>
            <tbody>
              {[
                ["Force 8 → 20 kN", "Hardness ↑", "↑", "yes"],
                ["MCC 0.30 → 0.50", "Hardness ↑", "↑", "yes"],
                ["MgSt 0.005 → 0.020", "Hardness ↓", "↓", "yes"],
                ["Dwell 15 → 60 ms", "Hardness ↑", "↑", "yes"],
                ["CCS 0.01 → 0.05", "DT ↓", "↓", "yes"],
              ].map((row) => (
                <tr key={row[0]}>
                  <td className="text-mutedstrong">{row[0]}</td>
                  <td className="text-muted">{row[1]}</td>
                  <td className="mono text-teal">{row[2]}</td>
                  <td>
                    <span className="pill pill-teal">{row[3]}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="mt-3 rounded-2xl border border-amber/15 bg-amber/[0.04] p-4 text-[11px] leading-relaxed text-amber/90">
          SHAP is a local attribution method for a fitted function. It answers “how much did each feature push
          this prediction?”, not “what happens in a real tablet press if we change this variable?”. Correlated
          inputs, confounders and dataset shift can distort attribution.
        </div>
      </Section>
    </div>
  );
}
