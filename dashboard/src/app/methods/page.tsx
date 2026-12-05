import { ArrowRight, BookOpen, CheckCircle2, FlaskConical, ShieldAlert } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import { PageHeader } from "@/components/ui/page-header";
import { Section } from "@/components/ui/section";
import methods from "@/data/methods.json";

const EQUATIONS = [
  {
    name: "Heckel densification",
    formula: (
      <span>
        ln(1 / (1 − D)) = K · P + A
      </span>
    ),
  },
  {
    name: "Ryshkewitch–Duckworth",
    formula: (
      <span>
        σ<sub>t</sub> = σ<sub>0</sub> · exp(−k<sub>b</sub> · ε)
      </span>
    ),
  },
  {
    name: "Fell–Newton hardness",
    formula: (
      <span>
        σ<sub>t</sub> = 2F / (π · D · t)
      </span>
    ),
  },
  {
    name: "Weibull dissolution",
    formula: (
      <span>
        Q(t) = Q<sub>∞</sub> · [1 − exp(−(t / τ)<sup>β</sup>)]
      </span>
    ),
  },
  {
    name: "USP <905> acceptance value",
    formula: (
      <span>
        AV = |M − X̄| + k · s
      </span>
    ),
  },
];

export default function MethodsPage() {
  return (
    <div>
      <PageHeader
        eyebrow="Methods, validation roadmap & limits"
        title={
          <>
            The fine print
            <br />
            <span className="text-gradient">is part of the product.</span>
          </>
        }
        description="Equations, data budget, regulatory crosswalk, the negative results, and the experiments that would be needed to make the claims real."
        actions={
          <>
            <Badge variant="benchmark">ICH Q8/Q9/Q10</Badge>
            <Badge variant="simulated">research use only</Badge>
            <Badge variant="danger">no GMP claim</Badge>
          </>
        }
      />

      <Section kicker="Model equations" title="What the simulator actually computes" description="Every equation is inspectable. Parameters are calibrated on public experimental data or declared as literature anchors.">
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
          {EQUATIONS.map((equation, index) => (
            <div key={equation.name} className="panel p-5">
              <div className="flex items-center gap-2 text-[10px] font-bold uppercase tracking-[0.12em] text-teal">
                <span className="mono">0{index + 1}</span>
                {equation.name}
              </div>
              <div className="mt-4 overflow-x-auto rounded-xl border border-line/70 bg-ink/40 p-4 font-mono text-[15px] text-mutedstrong">
                {equation.formula}
              </div>
            </div>
          ))}
        </div>
      </Section>

      <Section kicker="Data budget" title="1.47 GB downloaded, 1.9 GB hard cap" description="The 16.9 GB Zenodo archive was refused. The selected files maximize scientific value per byte.">
        <div className="panel overflow-hidden">
          <table className="data-table">
            <thead>
              <tr>
                <th>Source</th>
                <th>Size</th>
                <th>Role</th>
              </tr>
            </thead>
            <tbody>
              {[
                ["Zenodo pure compaction (raw)", "1.30 GB", "Heckel raw audit; pure MCC/DCPD/PGS"],
                ["Zenodo processed + true density", "0.11 GB", "RD constants, density–pressure tables"],
                ["Zenodo particle characterisation", "0.03 GB", "PSD and morphology descriptors"],
                ["Lek production", "0.03 GB", "1,005 batches + process time series"],
                ["FDT formulations", "< 1 MB", "1,982 formulations"],
                ["Riga validation", "< 1 MB", "5 formulations × 5 replicates"],
                ["Nat. Commun. benchmark", "0.004 GB", "546 validation points + 30k simulations"],
              ].map((row) => (
                <tr key={row[0]}>
                  <td className="text-mutedstrong">{row[0]}</td>
                  <td className="num text-teal">{row[1]}</td>
                  <td className="text-muted">{row[2]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>

      <Section kicker="Validation roadmap" title="The next experiment, not the next model" description="A minimal, pre-registered DoE to test the in-silico candidates. It has not been executed.">
        <div className="grid gap-4 lg:grid-cols-[1.05fr_0.95fr]">
          <div className="panel p-5">
            <div className="flex items-center gap-2 text-teal">
              <FlaskConical className="h-4 w-4" />
              <h3 className="display text-sm font-semibold">Proposed design</h3>
            </div>
            <div className="mt-4 space-y-3">
              {methods.validation_roadmap.map((item, index) => (
                <div key={item} className="flex gap-3">
                  <div className="mono grid h-7 w-7 shrink-0 place-items-center rounded-lg border border-teal/20 bg-teal/[0.06] text-[10px] text-teal">
                    {String(index + 1).padStart(2, "0")}
                  </div>
                  <p className="pt-1 text-[12px] leading-relaxed text-muted">{item}</p>
                </div>
              ))}
            </div>
            <div className="mt-4 flex items-center gap-2 rounded-xl border border-line/70 bg-white/[0.02] p-3 text-[11px] text-muted">
              <CheckCircle2 className="h-4 w-4 text-teal" />
              Primary endpoint: hardness at 14 kN for the best robust candidate vs control.
            </div>
          </div>
          <div className="panel p-5">
            <div className="flex items-center gap-2 text-amber">
              <ShieldAlert className="h-4 w-4" />
              <h3 className="display text-sm font-semibold">What would count as success?</h3>
            </div>
            <div className="mt-4 space-y-3 text-[12px] leading-relaxed text-muted">
              <p>Spearman ρ ≥ 0.7 between predicted and observed hardness across 12 formulation × force cells.</p>
              <p>Absolute hardness MAE ≤ 15 N on the experimental system.</p>
              <p>Correct sign for force, MCC and MgSt effects.</p>
              <p>No safety or processability failure.</p>
            </div>
            <div className="mt-4 rounded-xl border border-amber/15 bg-amber/[0.04] p-3 text-[11px] text-amber/90">
              A failure would be reported and used to revise the model, not hidden. The current Riga test already
              falsified the absolute-scale claim.
            </div>
          </div>
        </div>
      </Section>

      <Section kicker="Limitations" title="What this project does not establish" description="A portfolio project that hides its limits is not scientific.">
        <div className="grid gap-3 sm:grid-cols-2">
          {methods.limitations.map((limitation, index) => (
            <div key={limitation} className="flex gap-3 rounded-xl border border-line/70 bg-white/[0.015] p-3.5">
              <span className="mono text-[10px] text-rose">{String(index + 1).padStart(2, "0")}</span>
              <span className="text-[12px] leading-relaxed text-muted">{limitation}</span>
            </div>
          ))}
        </div>
      </Section>

      <Section kicker="Regulatory crosswalk" title="Aligned with the language of QbD, not a submission" description="ICH vocabulary structures the work. It does not claim compliance, validation or regulatory acceptance.">
        <div className="panel overflow-x-auto">
          <table className="data-table">
            <thead>
              <tr>
                <th>Reference</th>
                <th>Topic</th>
                <th>How it is used</th>
              </tr>
            </thead>
            <tbody>
              {[
                ["ICH Q8(R2)", "QbD, CQAs, CPPs, design space", "QTPP, CQA list, exploratory operating window"],
                ["ICH Q9(R1)", "Quality risk management", "FMEA-style severity and scenario ranking"],
                ["ICH Q10", "Pharmaceutical quality system", "Model lifecycle, versioning and change control"],
                ["USP <905>", "Uniformity of dosage units", "Acceptance-value illustration"],
                ["USP <711>", "Dissolution", "Q30 illustration, not a validated profile"],
                ["USP <1216>", "Tablet friability", "Friability target and empirical model"],
                ["Ph. Eur. 2.9.1 / 2.9.3", "Friability / disintegration", "Reference methods"],
              ].map((row) => (
                <tr key={row[0]}>
                  <td className="mono text-teal">{row[0]}</td>
                  <td className="text-mutedstrong">{row[1]}</td>
                  <td className="text-muted">{row[2]}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>

      <div className="mt-8 grid gap-4 lg:grid-cols-[1fr_auto] lg:items-center">
        <div className="rounded-2xl border border-amber/15 bg-amber/[0.04] p-4 text-[11px] leading-relaxed text-amber/90">
          <b>Research use only.</b> This platform is not a GMP-validated system and must not be used for regulatory
          submissions, batch release or clinical decisions. The next credible step is the experimental DoE above,
          not a larger model.
        </div>
        <a
          href="https://github.com/btbkhaled/pharmaceutical-manufacturing-intelligence"
          target="_blank"
          rel="noreferrer"
          className="flex items-center justify-center gap-2 rounded-xl border border-teal/25 bg-teal/[0.07] px-4 py-3 text-[11px] font-semibold text-teal transition hover:bg-teal/[0.12]"
        >
          <BookOpen className="h-4 w-4" />
          Read the technical report
          <ArrowRight className="h-3.5 w-3.5" />
        </a>
      </div>
    </div>
  );
}
