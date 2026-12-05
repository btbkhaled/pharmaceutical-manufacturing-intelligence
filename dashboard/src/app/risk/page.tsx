import { RiskExplorer } from "@/components/risk-explorer";
import { Badge } from "@/components/ui/badge";
import { PageHeader } from "@/components/ui/page-header";
import oos from "@/data/oos.json";

export default function RiskPage() {
  return (
    <div>
      <PageHeader
        eyebrow="Out-of-specification & risk"
        title={
          <>
            Where the process breaks —
            <br />
            <span className="text-gradient">and how confidently we can say it.</span>
          </>
        }
        description="Nine failure scenarios propagated through the simulator with Monte Carlo uncertainty. The probabilities are model-based and exploratory because the production dataset contains only released batches."
        actions={
          <>
            <Badge variant="simulated">simulated</Badge>
            <Badge variant="danger">no real OOS events</Badge>
            <Badge variant="benchmark">exploratory</Badge>
          </>
        }
      />
      <RiskExplorer scenarios={oos.scenarios} />
      <div className="mt-6 rounded-2xl border border-amber/15 bg-amber/[0.04] p-4 text-[11px] leading-relaxed text-amber/90">
        Do not use these probabilities for batch disposition. The model has not been validated against real OOS
        events, and the virtual formulation has not been manufactured. The highest-ranked risks are physically
        plausible — high MgSt for dissolution, low force for hardness/capping, high force for hardness above the
        upper limit — but plausibility is not validation.
      </div>
    </div>
  );
}
