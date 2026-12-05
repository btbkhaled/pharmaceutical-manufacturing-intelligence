import { OptimizationExplorer } from "@/components/optimization-explorer";
import { Badge } from "@/components/ui/badge";
import { PageHeader } from "@/components/ui/page-header";
import optimization from "@/data/optimization.json";

export default function OptimizationPage() {
  return (
    <div>
      <PageHeader
        eyebrow="Optimization"
        title={
          <>
            Find the trade-off,
            <br />
            <span className="text-gradient">not a fake single optimum.</span>
          </>
        }
        description="A five-objective NSGA-II search over formulation fractions and process settings. The front is filtered for feasibility. Every recommendation is an in-silico hypothesis, not a manufacturing instruction."
        actions={
          <>
            <Badge variant="simulated">in silico</Badge>
            <Badge variant="benchmark">NSGA-II</Badge>
            <Badge variant="danger">requires experiments</Badge>
          </>
        }
      />
      <OptimizationExplorer
        trials={optimization.trials}
        pareto={optimization.pareto}
        robust={optimization.robust}
        recommended={optimization.recommended}
      />
      <div className="mt-6 rounded-2xl border border-amber/15 bg-amber/[0.04] p-4 text-[11px] leading-relaxed text-amber/90">
        The feasible set is deliberately narrow: hardness 50–100 N, friability ≤ 1%, DT ≤ 900 s, Q30 ≥ 80%,
        weight RSD ≤ 2%, AV ≤ 15 and capping risk ≤ 0.5. These are not manufacturing instructions, not a design
        space and not a GMP batch record.
      </div>
    </div>
  );
}
