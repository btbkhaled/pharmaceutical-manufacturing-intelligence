import { CompressionLab } from "@/components/compression-lab";
import { Badge } from "@/components/ui/badge";
import { PageHeader } from "@/components/ui/page-header";
import lek from "@/data/lek.json";
import simulator from "@/data/simulator.json";

export default function CompressionPage() {
  return (
    <div>
      <PageHeader
        eyebrow="Compression lab"
        title={
          <>
            Mechanistic curves,
            <br />
            <span className="text-gradient">not a black box.</span>
          </>
        }
        description="Heckel densification, Ryshkewitch–Duckworth tensile strength and Fell–Newton hardness. The lab shows public experiments, the fitted model, the virtual force sweep and real production fingerprints."
        actions={
          <>
            <Badge variant="real">real experiments</Badge>
            <Badge variant="benchmark">calibrated</Badge>
            <Badge variant="simulated">reduced-order</Badge>
          </>
        }
      />
      <CompressionLab
        curves={simulator.zenodo_curves}
        validation={simulator.validation}
        forceGrid={simulator.virtual_force_grid}
        trajectories={lek.trajectories}
      />
      <div className="mt-6 rounded-2xl border border-amber/15 bg-amber/[0.04] p-4 text-[11px] leading-relaxed text-amber/90">
        <b>What does not transfer:</b> the Riga external test shows good rank transfer (ρ 0.87) but poor absolute
        tensile scale (MAE 5.9 MPa). Mechanistic parameters are material- and equipment-specific. Any new product
        requires experimental re-calibration.
      </div>
    </div>
  );
}
