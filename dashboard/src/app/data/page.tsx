import { AlertTriangle, Database, FileCheck2, Gauge, ShieldCheck } from "lucide-react";

import { BarChartBlock } from "@/components/charts/bar-chart";
import { Badge } from "@/components/ui/badge";
import { ChartCard } from "@/components/ui/chart-card";
import { PageHeader } from "@/components/ui/page-header";
import { Section } from "@/components/ui/section";
import datasets from "@/data/datasets.json";
import explorer from "@/data/explorer.json";

const SOURCE_STYLES: Record<string, "real" | "literature" | "benchmark"> = {
  real_production: "real",
  real_experimental: "real",
  literature_curated: "literature",
  published_benchmark: "benchmark",
};

const QUALITY = datasets.quality;

export default function DataPage() {
  return (
    <div>
      <PageHeader
        eyebrow="Data provenance"
        title={
          <>
            Small data, chosen on purpose.
            <br />
            <span className="text-gradient">Every point has a source.</span>
          </>
        }
        description="Five public sources, one 1.9 GB budget, and a strict separation between real production, real experiments, literature, benchmark and simulation. The 16.9 GB Zenodo archive was not downloaded wholesale."
        actions={
          <>
            <Badge variant="real">real production</Badge>
            <Badge variant="literature">literature</Badge>
            <Badge variant="benchmark">benchmark</Badge>
            <Badge variant="simulated">simulated</Badge>
          </>
        }
      />

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <div className="panel p-5">
          <div className="metric-label">Downloaded</div>
          <div className="metric-value mt-2 text-white">1.47 GB</div>
          <div className="metric-note mt-1">of a 1.9 GB hard cap</div>
          <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-white/5">
            <div className="h-full w-[77%] rounded-full bg-gradient-to-r from-teal to-cyan" />
          </div>
        </div>
        <div className="panel p-5">
          <div className="metric-label">Full Zenodo archive</div>
          <div className="metric-value mt-2 text-rose">16.9 GB</div>
          <div className="metric-note mt-1">refused: 90% imaging and raw blends</div>
        </div>
        <div className="panel p-5">
          <div className="metric-label">FDT APIs recovered</div>
          <div className="metric-value mt-2 text-white">{124 - QUALITY.fdt_api_imputed}</div>
          <div className="metric-note mt-1">exact descriptor match; {QUALITY.fdt_api_imputed} nearest-neighbour</div>
        </div>
        <div className="panel p-5">
          <div className="metric-label">Riga formulations</div>
          <div className="metric-value mt-2 text-white">{QUALITY.riga_formulations}</div>
          <div className="metric-note mt-1">× 5 replicates · external only</div>
        </div>
      </div>

      <Section
        kicker="Sources"
        title="What is inside the evidence base"
        description="Raw production, expression-level and equipment files are kept out of the public repository. Only derived aggregates and small curated tables are shipped."
      >
        <div className="grid gap-4 lg:grid-cols-2">
          {datasets.datasets.map((dataset) => (
            <div key={dataset.id} className="panel panel-hover p-5">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="display text-sm font-semibold text-white">{dataset.name}</h3>
                    <Badge variant={SOURCE_STYLES[dataset.source_type] ?? "neutral"}>
                      {dataset.source_type.replaceAll("_", " ")}
                    </Badge>
                  </div>
                  <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-[11px] text-muted">
                    <span>
                      <b className="text-mutedstrong">{dataset.rows.toLocaleString()}</b> {typeof dataset.rows === "number" ? "rows / scope" : ""}
                    </span>
                    <span>{dataset.columns} columns</span>
                    {dataset.period ? <span>{dataset.period}</span> : null}
                  </div>
                </div>
                <div className="grid h-9 w-9 shrink-0 place-items-center rounded-xl border border-line bg-white/[0.02] text-teal">
                  <Database className="h-4 w-4" />
                </div>
              </div>
              <p className="mt-3 text-[12px] leading-relaxed text-muted">{dataset.use}</p>
              <div className="mt-3 grid gap-2 border-t border-line/60 pt-3 text-[11px] sm:grid-cols-2">
                <div>
                  <div className="metric-label">Licence</div>
                  <div className="mt-1 text-muted">{dataset.license}</div>
                </div>
                <div>
                  <div className="metric-label">Redistribution</div>
                  <div className="mt-1 text-muted">{dataset.redistribution}</div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </Section>

      <Section
        kicker="Quality"
        title="What the audit found"
        description="The limitations are data properties, not model bugs. They are carried through the dashboard and the report."
      >
        <div className="grid gap-4 lg:grid-cols-3">
          <ChartCard title="FDT API coverage" subtitle="Top API groups after descriptor matching">
            <BarChartBlock
              data={explorer.api_counts.slice(0, 12).map((item) => ({ api: item.api, count: item.count }))}
              xKey="api"
              series={[{ key: "count", label: "Formulations", color: "#38bdf8" }]}
              height={320}
              horizontal
              xLabel="Formulations"
            />
          </ChartCard>
          <div className="panel p-5">
            <div className="flex items-center gap-2 text-rose">
              <AlertTriangle className="h-4 w-4" />
              <h3 className="display text-sm font-semibold">Known data issues</h3>
            </div>
            <div className="mt-4 space-y-3 text-[12px] leading-relaxed text-muted">
              <p>
                <b className="text-mutedstrong">FDT hardness units are heterogeneous.</b> Values are mostly
                kg/cm² or unspecified; tablet diameter is not always reported. No absolute Newton claims are made.
              </p>
              <p>
                <b className="text-mutedstrong">Cross-study methods dominate.</b> Different punches, speeds,
                hardness testers and disintegration methods are pooled. Group CV by API is necessary, not sufficient.
              </p>
              <p>
                <b className="text-mutedstrong">Lek is one product family.</b> All batches are released and within
                specification; there is no real OOS event to validate the risk classifier.
              </p>
              <p>
                <b className="text-mutedstrong">Riga is five formulations, not six.</b> The sixth file is a PDF
                readme. The verified count is 5 × 5 = 25 tablets.
              </p>
            </div>
          </div>
          <div className="panel p-5">
            <div className="flex items-center gap-2 text-teal">
              <ShieldCheck className="h-4 w-4" />
              <h3 className="display text-sm font-semibold">Leakage controls</h3>
            </div>
            <div className="mt-4 space-y-3 text-[12px] leading-relaxed text-muted">
              <p><b className="text-mutedstrong">FDT:</b> 5-fold GroupKFold by API. No API appears in both folds.</p>
              <p><b className="text-mutedstrong">Lek:</b> forward-in-time 70/30 split by month and batch; post-compression, coating, yield and release columns excluded.</p>
              <p><b className="text-mutedstrong">Zenodo:</b> leave-one-formulation-out; the mixture rule is refitted without the held-out system.</p>
              <p><b className="text-mutedstrong">Riga:</b> external only; no tensile or hardness data enter calibration.</p>
            </div>
          </div>
        </div>
      </Section>

      <Section
        kicker="Missingness"
        title="What is missing is part of the data"
        description="Zero-coded physical properties were treated as missing, not as real zeros. The FDT powder block has substantial missingness; the Lek material block is almost complete."
      >
        <ChartCard title="Missing values by field" subtitle="Percentage of rows missing after the audit">
          <BarChartBlock
            data={[
              ...Object.entries(QUALITY.fdt_missing).map(([key, value]) => ({
                field: `FDT · ${key.replaceAll("_", " ")}`,
                missing: value * 100,
              })),
              ...Object.entries(QUALITY.lek_missing).map(([key, value]) => ({
                field: `Lek · ${key.replaceAll("_", " ")}`,
                missing: value * 100,
              })),
            ]}
            xKey="field"
            series={[{ key: "missing", label: "Missing (%)", color: "#fbbf24" }]}
            height={300}
            horizontal
            xLabel="% missing"
          />
        </ChartCard>
      </Section>

      <Section
        kicker="Budget"
        title="What the 1.47 GB buys"
        description="The raw pure-compaction archive supports a mechanistic audit; the preprocessed blend tables and published RD constants do the calibration work. Raw blends, crushing and tomography were deliberately excluded."
      >
        <div className="panel overflow-hidden">
          <table className="data-table">
            <thead>
              <tr>
                <th>Block</th>
                <th>Size</th>
                <th>Role</th>
                <th>In public repo</th>
              </tr>
            </thead>
            <tbody>
              {[
                ["Zenodo raw pure compaction", "1.30 GB", "Heckel / Kawakita raw audit", "No · gitignored"],
                ["Zenodo processed + true density", "0.11 GB", "RD constants, density–pressure tables", "No · derived only"],
                ["Zenodo particle characterisation", "0.03 GB", "PSD and morphology descriptors", "No · derived only"],
                ["Lek production + time series", "0.03 GB", "1,005 batches, 10-second trajectories", "No · derived only"],
                ["FDT formulations", "< 1 MB", "1,982 formulations, 124 APIs", "Small curated sample"],
                ["Riga validation", "< 1 MB", "5 formulations × 5 replicates", "No · derived only"],
                ["Nat. Commun. benchmark", "0.004 GB", "546 validation points + 30k simulations", "Derived benchmark"],
              ].map((row) => (
                <tr key={row[0]}>
                  <td className="font-medium text-mutedstrong">{row[0]}</td>
                  <td className="num text-teal">{row[1]}</td>
                  <td className="text-muted">{row[2]}</td>
                  <td className="text-muted">{row[3]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>

      <div className="mt-8 flex items-start gap-3 rounded-2xl border border-line/70 bg-white/[0.015] p-4 text-[11px] leading-relaxed text-muted">
        <FileCheck2 className="mt-0.5 h-4 w-4 shrink-0 text-teal" />
        <span>
          Data are used under their original licences. The Lek Figshare record has no explicit dataset licence;
          only derived aggregates are published. FDT is CC0. Zenodo and Riga are CC BY 4.0. The Nat. Commun.
          source data are CC BY 4.0; its full repository is CC BY-NC and is not redistributed.
        </span>
      </div>
    </div>
  );
}
