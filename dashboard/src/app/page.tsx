import Link from "next/link";
import {
  ArrowRight,
  BadgeCheck,
 Beaker,
  Database,
  FlaskConical,
  Gauge,
  GitBranch,
  Layers3,
  ShieldAlert,
  Sparkles,
  Target,
} from "lucide-react";

import { DonutChartBlock } from "@/components/charts/donut-chart";
import { LineChartBlock } from "@/components/charts/line-chart";
import { RadarChartBlock } from "@/components/charts/radar-chart";
import { Badge } from "@/components/ui/badge";
import { Finding } from "@/components/ui/finding";
import { Section } from "@/components/ui/section";
import { StatCard } from "@/components/ui/stat-card";
import overview from "@/data/overview.json";
import simulator from "@/data/simulator.json";

const prediction = overview.default_virtual_tablet.prediction;
const formulation = overview.default_virtual_tablet.formulation;
const forceGrid = simulator.virtual_force_grid;

const radar = [
  { axis: "Hardness", value: Math.min(100, prediction.hardness_n), target: 80 },
  { axis: "Low friability", value: Math.max(0, 100 - prediction.friability_pct * 100), target: 90 },
  { axis: "Fast DT", value: Math.max(0, 100 - prediction.disintegration_s / 9), target: 85 },
  { axis: "Q30", value: prediction.dissolution_q30_pct, target: 90 },
  { axis: "Low capping", value: Math.max(0, 100 - prediction.capping_risk * 100), target: 90 },
];

const composition = [
  { name: "API", value: formulation.api_fraction },
  { name: "MCC", value: formulation.mcc_fraction },
  { name: "Lactose", value: formulation.lactose_fraction },
  { name: "CCS", value: formulation.ccs_fraction },
  { name: "MgSt", value: formulation.mgst_fraction },
  { name: "Silica", value: formulation.silica_fraction },
].filter((item) => item.value > 0);

const EXPLORE = [
  {
    href: "/formulation",
    title: "Formulation studio",
    text: "Change composition and process. Watch the quality profile, uncertainty band and trade-offs move.",
    icon: FlaskConical,
    accent: "text-teal",
  },
  {
    href: "/compression",
    title: "Compression lab",
    text: "Experimental density–pressure curves, Heckel fits, real process fingerprints and force sweeps.",
    icon: Gauge,
    accent: "text-cyan",
  },
  {
    href: "/models",
    title: "Quality models",
    text: "Forward-in-time production models, group-CV formulation models, conformal intervals and ROC curves.",
    icon: Layers3,
    accent: "text-violet",
  },
  {
    href: "/optimization",
    title: "Optimization",
    text: "A five-objective Pareto front, robust candidates and a re-ranking interface.",
    icon: Target,
    accent: "text-amber",
  },
];

export default function Home() {
  return (
    <div className="space-y-2">
      <section className="reveal relative overflow-hidden rounded-[28px] border border-teal/15 bg-gradient-to-br from-panel2/95 via-panel/90 to-ink/95 p-6 shadow-[0_30px_80px_rgba(0,0,0,0.30)] sm:p-8 lg:p-10">
        <div className="hero-glow hero-glow-teal" />
        <div className="hero-glow hero-glow-cyan" />
        <div className="relative grid gap-8 lg:grid-cols-[1.2fr_0.8fr] lg:items-center">
          <div>
            <div className="eyebrow">Signature Project 03 · Pharmaceutical Manufacturing</div>
            <h1 className="display mt-3 max-w-3xl text-4xl font-extrabold leading-[0.98] text-white sm:text-5xl lg:text-[4.2rem]">
              From powder to tablet.
              <br />
              <span className="text-gradient">A calibrated compression digital twin.</span>
            </h1>
            <p className="mt-5 max-w-2xl text-sm leading-relaxed text-mutedstrong sm:text-base">
              Predicting tablet quality from formulation and direct-compression process parameters — with
              1,005 real production batches, 1,982 literature formulations, 18 experimental systems and an
              honest account of where the evidence stops.
            </p>
            <div className="mt-6 flex flex-wrap gap-2">
              <Badge variant="real">
                <span className="h-1.5 w-1.5 rounded-full bg-teal" /> 1,005 real batches
              </Badge>
              <Badge variant="literature">1,982 formulations</Badge>
              <Badge variant="benchmark">18 experimental systems</Badge>
              <Badge variant="simulated">Research use only</Badge>
            </div>
            <div className="mt-7 flex flex-wrap items-center gap-3">
              <Link
                href="/formulation"
                className="inline-flex items-center gap-2 rounded-xl bg-teal px-4 py-2.5 text-[12px] font-bold text-[#04201d] shadow-[0_10px_30px_rgba(45,212,191,0.22)] transition hover:brightness-110"
              >
                <Beaker className="h-4 w-4" />
                Open formulation studio
                <ArrowRight className="h-3.5 w-3.5" />
              </Link>
              <Link
                href="/models"
                className="inline-flex items-center gap-2 rounded-xl border border-line px-4 py-2.5 text-[12px] font-semibold text-mutedstrong transition hover:border-teal/30 hover:text-white"
              >
                See the evidence
              </Link>
            </div>
          </div>

          <div className="relative">
            <div className="absolute -inset-4 rounded-[28px] bg-gradient-to-br from-teal/10 via-cyan/5 to-violet/10 blur-2xl" />
            <div className="relative rounded-[24px] border border-line/80 bg-ink/55 p-4 backdrop-blur">
              <div className="flex items-center justify-between">
                <div>
                  <div className="metric-label">Default virtual tablet</div>
                  <div className="display mt-1 text-lg font-bold text-white">25% paracetamol IR</div>
                </div>
                <Badge variant="simulated">simulated</Badge>
              </div>
              <RadarChartBlock data={radar} height={230} />
              <div className="grid grid-cols-3 gap-2 border-t border-line/60 pt-3">
                <div>
                  <div className="metric-label">Hardness</div>
                  <div className="mono mt-1 text-sm text-white">{prediction.hardness_n.toFixed(0)} N</div>
                </div>
                <div>
                  <div className="metric-label">Friability</div>
                  <div className="mono mt-1 text-sm text-white">{prediction.friability_pct.toFixed(2)}%</div>
                </div>
                <div>
                  <div className="metric-label">Q30</div>
                  <div className="mono mt-1 text-sm text-white">{prediction.dissolution_q30_pct.toFixed(0)}%</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <div className="mt-5 grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Production reality" value="1,005" note="Lek batches · 2018–2021" icon={<Database className="h-4 w-4" />} delay={40} />
        <StatCard label="Literature formulations" value="1,982" note="FDT · 124 APIs" accent="cyan" icon={<Layers3 className="h-4 w-4" />} delay={90} />
        <StatCard label="Experimental systems" value="18" note="13 Zenodo + 5 Riga" accent="violet" icon={<FlaskConical className="h-4 w-4" />} delay={140} />
        <StatCard label="Data downloaded" value="1.47 GB" note="hard cap 1.9 GB · raw gitignored" accent="amber" icon={<GitBranch className="h-4 w-4" />} delay={190} />
      </div>

      <Section
        kicker="The evidence"
        title="What works. What does not. Both are in the product."
        description="A model can be useful for screening while remaining unsuitable for release. The project keeps that distinction explicit and reports negative results instead of tuning them away."
      >
        <div className="grid gap-4 lg:grid-cols-2">
          <div className="space-y-3">
            <Finding tone="positive" title="Production tensile strength">
              Forward-in-time holdout on 302 batches: <b>R² 0.76</b>, MAE 0.10 MPa versus 0.30 MPa for the
              mean baseline. Strong enough for process understanding, not for batch release.
            </Finding>
            <Finding tone="positive" title="Mechanistic density transfer">
              Leave-one-formulation-out on 13 Zenodo systems: <b>R² 0.80</b>, Spearman 0.95. The density
              response transfers across unseen excipient formulations.
            </Finding>
            <Finding tone="positive" title="External rank transfer">
              Riga MCC/CaHPO₄: <b>Spearman 0.87</b> for tensile ranking and 0.92 for hardness ranking. The
              ordering transfers even though the absolute scale does not.
            </Finding>
          </div>
          <div className="space-y-3">
            <Finding tone="negative" title="Absolute mechanistic transfer fails">
              Riga tensile MAE <b>5.9 MPa</b> and hardness MAE 295 N. Mechanistic parameters are material- and
              equipment-specific; a new system needs re-calibration.
            </Finding>
            <Finding tone="negative" title="Literature-only hardness and friability fail">
              Across 124 APIs, no FDT model beats the mean baseline for reported hardness or friability.
              Cross-study units and methods dominate the signal.
            </Finding>
            <Finding tone="warning" title="The virtual tablet is a hypothesis">
              The 25% paracetamol tablet has not been manufactured. Optimisation and OOS outputs are
              in-silico hypotheses, not set-points.
            </Finding>
          </div>
        </div>
      </Section>

      <Section
        kicker="Evidence chain"
        title="Three real tiers, one virtual application"
        description="Every chart carries a provenance badge. Real production, real experiments, literature and simulation are never silently mixed."
      >
        <div className="grid gap-4 md:grid-cols-3">
          {[
            {
              tier: "Tier 3",
              title: "Production",
              value: "1,005",
              text: "Released batches. Process → tensile, dissolution, weight RSD. Temporal holdout.",
              icon: Database,
              badge: "real",
            },
            {
              tier: "Tier 1",
              title: "Experiments",
              value: "18",
              text: "13 Zenodo formulations + 5 Riga formulations. Mechanistic calibration and external test.",
              icon: FlaskConical,
              badge: "real",
            },
            {
              tier: "Tier 2",
              title: "Literature",
              value: "1,982",
              text: "124 APIs. Formulation → hardness, friability, disintegration. Group CV by API.",
              icon: Layers3,
              badge: "literature",
            },
          ].map((item, index) => {
            const Icon = item.icon;
            return (
              <div key={item.title} className="panel panel-hover reveal p-5" style={{ animationDelay: `${index * 80}ms` }}>
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2 text-[10px] font-bold uppercase tracking-[0.14em] text-muted">
                    <Icon className="h-3.5 w-3.5 text-teal" />
                    {item.tier}
                  </div>
                  <Badge variant={item.badge as "real" | "literature"}>{item.badge}</Badge>
                </div>
                <div className="display mt-4 text-3xl font-bold text-white">{item.value}</div>
                <div className="mt-1 text-sm font-semibold text-mutedstrong">{item.title}</div>
                <p className="mt-2 text-[12px] leading-relaxed text-muted">{item.text}</p>
              </div>
            );
          })}
        </div>
      </Section>

      <Section
        kicker="Application"
        title="The default virtual tablet"
        description="A transparent scenario used to demonstrate optimisation, uncertainty and OOS reasoning. It is not an experimental formulation."
        actions={<Link href="/formulation" className="pill pill-teal">Open studio <ArrowRight className="h-3 w-3" /></Link>}
      >
        <div className="grid gap-4 lg:grid-cols-[1fr_0.8fr_0.8fr]">
          <div className="panel p-4">
            <div className="mb-2 flex items-center justify-between">
              <h3 className="display text-[13px] font-semibold text-white">Hardness vs force</h3>
              <span className="text-[10px] text-muted">5–30 kN</span>
            </div>
            <LineChartBlock
              data={forceGrid}
              xKey="force_kn"
              series={[{ key: "hardness_n", label: "Hardness (N)", color: "#2dd4bf" }]}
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
            <h3 className="display text-[13px] font-semibold text-white">Composition</h3>
            <p className="mb-1 mt-1 text-[10px] text-muted">300 mg · 9 mm round</p>
            <DonutChartBlock data={composition} height={240} label="100%" />
          </div>
          <div className="panel p-4">
            <h3 className="display text-[13px] font-semibold text-white">Default prediction</h3>
            <div className="mt-3 space-y-3">
              {[
                ["Hardness", `${prediction.hardness_n.toFixed(0)} N`, "text-teal"],
                ["Friability", `${prediction.friability_pct.toFixed(2)} %`, "text-amber"],
                ["Disintegration", `${prediction.disintegration_s.toFixed(0)} s`, "text-cyan"],
                ["Q30", `${prediction.dissolution_q30_pct.toFixed(0)} %`, "text-violet"],
                ["Weight RSD", `${prediction.weight_rsd_pct.toFixed(2)} %`, "text-mutedstrong"],
              ].map(([label, value, color]) => (
                <div key={label} className="flex items-center justify-between border-b border-line/50 pb-2 last:border-0">
                  <span className="text-[11px] text-muted">{label}</span>
                  <span className={`mono text-[13px] font-semibold ${color}`}>{value}</span>
                </div>
              ))}
            </div>
            <div className="mt-3 rounded-lg border border-amber/15 bg-amber/[0.04] px-2.5 py-2 text-[10px] leading-relaxed text-amber/90">
              {overview.default_virtual_tablet.mcs_class}
            </div>
          </div>
        </div>
      </Section>

      <Section
        kicker="Explore"
        title="Four ways into the platform"
        description="The dashboard is a workspace, not a slide deck. Start with the live simulator, then inspect the evidence behind it."
      >
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {EXPLORE.map((item, index) => {
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                className="panel panel-hover reveal group p-5"
                style={{ animationDelay: `${index * 70}ms` }}
              >
                <div className={`grid h-9 w-9 place-items-center rounded-xl border border-line bg-white/[0.02] ${item.accent}`}>
                  <Icon className="h-4 w-4" />
                </div>
                <h3 className="display mt-4 text-sm font-semibold text-white">{item.title}</h3>
                <p className="mt-2 text-[12px] leading-relaxed text-muted">{item.text}</p>
                <div className="mt-4 flex items-center gap-1 text-[10px] font-semibold text-teal opacity-80 transition group-hover:opacity-100">
                  Explore <ArrowRight className="h-3 w-3" />
                </div>
              </Link>
            );
          })}
        </div>
      </Section>

      <section className="mt-10 flex flex-col gap-3 rounded-2xl border border-amber/15 bg-amber/[0.04] px-5 py-4 text-[11px] leading-relaxed text-amber/90 sm:flex-row sm:items-center sm:justify-between">
        <span className="flex items-center gap-2">
          <ShieldAlert className="h-4 w-4" />
          Research use only. Not a GMP-validated system. Not for regulatory submissions, batch release or clinical decisions.
        </span>
        <span className="flex items-center gap-2 text-muted">
          <BadgeCheck className="h-4 w-4 text-teal" />
          <Sparkles className="h-3.5 w-3.5" />
          All real and simulated points are labelled.
        </span>
      </section>
    </div>
  );
}
