import { ScatterChartBlock } from "@/components/charts/scatter-chart";
import { ModelsExplorer } from "@/components/models-explorer";
import { Badge } from "@/components/ui/badge";
import { ChartCard } from "@/components/ui/chart-card";
import { Finding } from "@/components/ui/finding";
import { PageHeader } from "@/components/ui/page-header";
import { Section } from "@/components/ui/section";
import benchmark from "@/data/benchmark.json";
import fdt from "@/data/fdt.json";
import lek from "@/data/lek.json";
import models from "@/data/models.json";

const porosity = benchmark.points
  .filter((point) => point.target === "porosity")
  .map((point) => ({ measured: point.measured, predicted: point.predicted }));
const tensile = benchmark.points
  .filter((point) => point.target === "tensile_strength_mpa")
  .map((point) => ({ measured: point.measured, predicted: point.predicted }));

export default function ModelsPage() {
  return (
    <div>
      <PageHeader
        eyebrow="Quality models"
        title={
          <>
            Real-data models,
            <br />
            <span className="text-gradient">with the baseline left in the room.</span>
          </>
        }
        description="Production and literature data are modelled separately. Validation respects time and API groups. If a model does not beat the mean baseline, the dashboard says so — and keeps the negative result."
        actions={
          <>
            <Badge variant="real">real production</Badge>
            <Badge variant="literature">literature</Badge>
            <Badge variant="benchmark">no leakage</Badge>
          </>
        }
      />

      <ModelsExplorer
        leaderboard={models.leaderboard}
        lekPredictions={lek.predictions}
        fdtPredictions={fdt.predictions}
        intervals={lek.intervals}
        intervalPoints={lek.interval_points}
        classifiers={lek.classifiers}
      />

      <Section
        kicker="Published benchmark"
        title="An independent digital formulator"
        description="The 2026 Nature Communications source data provide 546 predicted-vs-measured points from an independent platform. They are not used for training; they are a sanity check on the wider field."
      >
        <div className="grid gap-4 lg:grid-cols-2">
          <ChartCard title="Porosity" subtitle="Published predicted vs measured">
            <ScatterChartBlock data={porosity} xKey="measured" yKey="predicted" xLabel="Measured porosity" yLabel="Predicted porosity" identity height={300} />
          </ChartCard>
          <ChartCard title="Tensile strength" subtitle="Published predicted vs measured (MPa)">
            <ScatterChartBlock data={tensile} xKey="measured" yKey="predicted" xLabel="Measured (MPa)" yLabel="Predicted (MPa)" identity height={300} />
          </ChartCard>
        </div>
      </Section>

      <div className="mt-6 grid gap-4 lg:grid-cols-3">
        <Finding tone="positive" title="Production tensile strength">
          XGBoost reaches R² 0.76 and MAE 0.10 MPa on 302 future batches. Strong enough for process
          understanding and early warning, not for release.
        </Finding>
        <Finding tone="warning" title="Dissolution and weight RSD">
          Dissolution MAE improves slightly (2.44% vs 2.71%), but R² is unstable because released-batch
          variance is small. Weight RSD has a modest R² 0.11. Screening only.
        </Finding>
        <Finding tone="negative" title="FDT hardness and friability">
          No formulation-only model beats the mean baseline across 124 APIs. Cross-study units and methods
          dominate the signal. This is a genuine negative result.
        </Finding>
      </div>
    </div>
  );
}
