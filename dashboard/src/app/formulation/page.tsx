import { AlertTriangle, ArrowUpRight, FlaskConical } from "lucide-react";

import { FormulationStudio } from "@/components/formulation-studio";
import { Badge } from "@/components/ui/badge";
import { PageHeader } from "@/components/ui/page-header";
import simulator from "@/data/simulator.json";
import type { Calibration } from "@/lib/simulator";

export default function FormulationPage() {
  return (
    <div>
      <PageHeader
        eyebrow="Formulation studio"
        title={
          <>
            Change the formulation.
            <br />
            <span className="text-gradient">Watch the quality profile move.</span>
          </>
        }
        description="A live TypeScript port of the reduced-order simulator. Everything is computed in your browser from the public calibration. It is a mechanistic sandbox, not a validated product model."
        actions={
          <>
            <Badge variant="simulated">simulated</Badge>
            <Badge variant="benchmark">mechanistic</Badge>
            <Badge variant="danger">research use only</Badge>
          </>
        }
      />

      <FormulationStudio calibration={simulator.calibration as Calibration} />

      <div className="mt-6 grid gap-4 lg:grid-cols-3">
        <div className="panel p-5">
          <div className="flex items-center gap-2 text-teal">
            <FlaskConical className="h-4 w-4" />
            <h3 className="display text-sm font-semibold">What is real here?</h3>
          </div>
          <p className="mt-3 text-[12px] leading-relaxed text-muted">
            The calibration parameters come from 13 Zenodo density–pressure formulations and 12 published
            Ryshkewitch–Duckworth parameter sets. The live equations are the same as the Python pipeline.
          </p>
        </div>
        <div className="panel p-5">
          <div className="flex items-center gap-2 text-amber">
            <AlertTriangle className="h-4 w-4" />
            <h3 className="display text-sm font-semibold">What is extrapolated?</h3>
          </div>
          <p className="mt-3 text-[12px] leading-relaxed text-muted">
            Paracetamol and lactose use conservative literature anchors, not fitted values. The virtual tablet
            sits outside the MCC/DCPD/PGS calibration subspace. Treat the numbers as relative hypotheses.
          </p>
        </div>
        <div className="panel p-5">
          <div className="flex items-center gap-2 text-cyan">
            <ArrowUpRight className="h-4 w-4" />
            <h3 className="display text-sm font-semibold">What next?</h3>
          </div>
          <p className="mt-3 text-[12px] leading-relaxed text-muted">
            Use the batch-record download to capture a scenario, then test the top candidates with the
            pre-registered DoE in the methods page. Do not use this page for batch release.
          </p>
        </div>
      </div>
    </div>
  );
}
