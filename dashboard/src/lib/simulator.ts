export type Formulation = {
  api: number;
  mcc: number;
  lactose: number;
  dcpd: number;
  ccs: number;
  mgst: number;
  silica: number;
};

export type Process = {
  force: number;
  speed: number;
  dwell: number;
};

export type SimulationResult = {
  porosity: number;
  relativeDensity: number;
  tensile: number;
  hardness: number;
  thickness: number;
  friability: number;
  disintegration: number;
  q30: number;
  weightRsd: number;
  acceptanceValue: number;
  cappingRisk: number;
  trueDensity: number;
  pressure: number;
  elasticRecovery: number;
  lubricantFactor: number;
  strainFactor: number;
};

export type MixtureRule = {
  log_scale: boolean;
  intercept: number;
  coefficients: Record<string, number>;
};

export type Calibration = {
  heckel_k: MixtureRule;
  heckel_a: MixtureRule;
  sigma0: MixtureRule;
  kb: MixtureRule;
  strain_rate_exponent: number;
  elastic_recovery_intercept: number;
  elastic_recovery_mcc: number;
  elastic_recovery_force: number;
  friability_intercept: number;
  friability_hardness_exponent: number;
  disintegration_intercept: number;
  disintegration_hardness_exponent: number;
  lubricant_penalty_per_pct: number;
};

type Material = {
  rho: number;
  k: number;
  a: number;
  sigma0: number;
  kb: number;
  solubility: number;
};

export const MATERIALS: Record<string, Material> = {
  mcc: { rho: 1.6374, k: 0.005565, a: 0.983, sigma0: 21.7, kb: 6.6, solubility: 0 },
  dcpd: { rho: 2.438, k: 0.001996, a: 1.2533, sigma0: 20.5, kb: 15.0, solubility: 0 },
  pgs: { rho: 1.661, k: 0.003164, a: 1.0358, sigma0: 23.8, kb: 10.8, solubility: 0 },
  lactose: { rho: 1.52, k: 0.0025, a: 1.05, sigma0: 15.0, kb: 9.0, solubility: 200 },
  api: { rho: 1.293, k: 0.0015, a: 0.95, sigma0: 8.0, kb: 12.0, solubility: 14 },
  ccs: { rho: 1.6, k: 0.003, a: 1.0, sigma0: 12.0, kb: 10.0, solubility: 0 },
  mgst: { rho: 1.09, k: 0.001, a: 1.1, sigma0: 5.0, kb: 15.0, solubility: 0 },
  silica: { rho: 2.2, k: 0.0005, a: 1.2, sigma0: 3.0, kb: 18.0, solubility: 0 },
};

export const DEFAULT_FORMULATION: Formulation = {
  api: 0.25,
  mcc: 0.405,
  lactose: 0.30,
  dcpd: 0,
  ccs: 0.03,
  mgst: 0.01,
  silica: 0.005,
};

export const DEFAULT_PROCESS: Process = { force: 12, speed: 40, dwell: 40 };

export function normalizeFormulation(input: Formulation): Formulation {
  const total = Object.values(input).reduce((sum, value) => sum + value, 0);
  if (total <= 0) return { ...DEFAULT_FORMULATION };
  return {
    api: input.api / total,
    mcc: input.mcc / total,
    lactose: input.lactose / total,
    dcpd: input.dcpd / total,
    ccs: input.ccs / total,
    mgst: input.mgst / total,
    silica: input.silica / total,
  };
}

export function formulationMaterials(formulation: Formulation): Record<string, number> {
  return {
    api: formulation.api,
    mcc: formulation.mcc,
    lactose: formulation.lactose,
    dcpd: formulation.dcpd,
    pgs: 0,
    ccs: formulation.ccs,
    mgst: formulation.mgst,
    silica: formulation.silica,
  };
}

function weighted(materials: Record<string, number>, key: keyof Material): number {
  return Object.entries(materials).reduce((sum, [name, fraction]) => {
    const value = MATERIALS[name]?.[key];
    return sum + (value ?? 0) * fraction;
  }, 0);
}

function rule(rule: MixtureRule, composition: Record<string, number>): number {
  const raw =
    rule.intercept +
    Object.entries(rule.coefficients).reduce(
      (sum, [key, coefficient]) => sum + coefficient * (composition[key] ?? 0),
      0,
    );
  return rule.log_scale ? Math.exp(raw) : raw;
}

function trueDensity(materials: Record<string, number>): number {
  const inverse = Object.entries(materials).reduce((sum, [name, fraction]) => {
    const rho = MATERIALS[name]?.rho;
    return rho ? sum + fraction / rho : sum;
  }, 0);
  return 1 / Math.max(inverse, 1e-9);
}

export function simulate(
  formulationInput: Formulation,
  process: Process,
  calibration: Calibration,
): SimulationResult {
  const formulation = normalizeFormulation(formulationInput);
  const materials = formulationMaterials(formulation);
  const rho = trueDensity(materials);
  const area = Math.PI * (9 / 2) ** 2;
  const pressure = (process.force * 1000) / area;

  const excipientTotal = Math.max(formulation.mcc + formulation.dcpd, 1e-9);
  const composition = {
    mcc_fraction: formulation.mcc / excipientTotal,
    dcpd_fraction: formulation.dcpd / excipientTotal,
    pgs_fraction: 0,
  };
  const excipientFraction = Math.max(1e-9, 1 - formulation.api - formulation.lactose);
  const kBlend = rule(calibration.heckel_k, composition);
  const aBlend = rule(calibration.heckel_a, composition);
  const k = excipientFraction * kBlend + (1 - excipientFraction) * weighted(materials, "k");
  const a = excipientFraction * aBlend + (1 - excipientFraction) * weighted(materials, "a");

  const densification = k * pressure + a;
  const dIn = Math.min(
    0.999,
    Math.max(0.05, 1 - Math.exp(-Math.min(50, Math.max(-50, densification)))),
  );
  const er = Math.min(
    20,
    Math.max(
      0.5,
      calibration.elastic_recovery_intercept +
        calibration.elastic_recovery_mcc * formulation.mcc +
        calibration.elastic_recovery_force * process.force,
    ),
  );
  const dOut = Math.min(0.995, Math.max(0.05, dIn / (1 + er / 100)));
  const porosity = 1 - dOut;

  const useMixture = formulation.api + formulation.lactose < 0.01;
  const sigma0 = useMixture ? rule(calibration.sigma0, composition) : weighted(materials, "sigma0");
  const kb = useMixture ? rule(calibration.kb, composition) : weighted(materials, "kb");
  const lubricantFactor = Math.exp(-calibration.lubricant_penalty_per_pct * formulation.mgst * 100);
  const strainFactor = (process.dwell / 50) ** calibration.strain_rate_exponent;
  const tensile = Math.max(0.01, sigma0 * Math.exp(-kb * porosity) * lubricantFactor * strainFactor);

  const thickness = Math.min(20, Math.max(0.5, 300 / (rho * dOut * area)));
  const hardness = (tensile * Math.PI * 9 * thickness) / 2;

  const friability = Math.min(
    20,
    Math.max(
      0,
      Math.exp(
        calibration.friability_intercept +
          calibration.friability_hardness_exponent * Math.log(Math.max(hardness, 1)),
      ),
    ),
  );

  const disintegration = Math.min(
    1800,
    Math.max(
      1,
      Math.exp(
        calibration.disintegration_intercept +
          calibration.disintegration_hardness_exponent * Math.log(Math.max(hardness, 1)),
      ) *
        ((1 + 0.8 * formulation.mgst * 100) / (1 + 8 * formulation.ccs)),
    ),
  );

  const dissolutionK = Math.min(
    5,
    Math.max(
      0.02,
      0.02 +
        0.6 * porosity +
        1.5 * formulation.ccs -
        0.1 * formulation.mgst * 100 +
        0.002 * MATERIALS.api.solubility,
    ),
  );
  const q30 = Math.min(100, Math.max(0, 100 * (1 - Math.exp(-dissolutionK * 30 ** 0.8))));

  const weightRsd = Math.min(
    8,
    Math.max(0.2, 0.45 + 1.6 * (process.speed / 80) + 0.6 * Math.max(0, 0.95 - dOut)),
  );
  const acceptanceValue = Math.min(50, 2.4 * weightRsd);
  const cappingRisk = Math.min(
    1,
    Math.max(0, (er - 12) / 8) + Math.max(0, (porosity - 0.22) / 0.1),
  );

  return {
    porosity,
    relativeDensity: dOut,
    tensile,
    hardness,
    thickness,
    friability,
    disintegration,
    q30,
    weightRsd,
    acceptanceValue,
    cappingRisk,
    trueDensity: rho,
    pressure,
    elasticRecovery: er,
    lubricantFactor,
    strainFactor,
  };
}

export function mcsClass(formulation: Formulation, result: SimulationResult): string {
  const normalized = normalizeFormulation(formulation);
  if (normalized.api >= 0.4 || result.tensile < 1) return "C · poor compactability / granulation likely";
  if (result.friability > 1 || result.cappingRisk > 0.5) return "B · direct compression risky";
  return "A · direct compression plausible";
}

export function forceSweep(
  formulation: Formulation,
  process: Process,
  calibration: Calibration,
  n = 26,
) {
  return Array.from({ length: n }, (_, index) => {
    const force = 5 + (index / (n - 1)) * 25;
    const result = simulate(formulation, { ...process, force }, calibration);
    return {
      force,
      hardness: result.hardness,
      friability: result.friability,
      disintegration: result.disintegration,
      q30: result.q30,
      porosity: result.porosity,
      capping: result.cappingRisk,
    };
  });
}

function seededNoise(seed: number): number {
  const x = Math.sin(seed * 12.9898) * 43758.5453;
  return x - Math.floor(x);
}

export function simulateBand(
  formulation: Formulation,
  process: Process,
  calibration: Calibration,
  n = 48,
) {
  const samples = Array.from({ length: n }, (_, index) => {
    const force = process.force * (1 + (seededNoise(index + 1) - 0.5) * 0.1);
    const speed = process.speed * (1 + (seededNoise(index + 51) - 0.5) * 0.2);
    const dwell = process.dwell * (1 + (seededNoise(index + 101) - 0.5) * 0.2);
    const mgst = Math.min(
      0.05,
      Math.max(0, formulation.mgst + (seededNoise(index + 151) - 0.5) * 0.006),
    );
    return simulate(
      { ...formulation, mgst },
      { force, speed, dwell },
      calibration,
    );
  });
  const quantile = (values: number[], q: number) => {
    const sorted = [...values].sort((a, b) => a - b);
    const position = (sorted.length - 1) * q;
    const base = Math.floor(position);
    const rest = position - base;
    return sorted[base] + (sorted[Math.min(base + 1, sorted.length - 1)] - sorted[base]) * rest;
  };
  const keys: (keyof SimulationResult)[] = [
    "hardness",
    "friability",
    "disintegration",
    "q30",
    "weightRsd",
    "cappingRisk",
  ];
  return Object.fromEntries(
    keys.map((key) => {
      const values = samples.map((sample) => sample[key]);
      return [
        key,
        {
          mean: values.reduce((sum, value) => sum + value, 0) / values.length,
          p05: quantile(values, 0.05),
          p95: quantile(values, 0.95),
        },
      ];
    }),
  ) as Record<(typeof keys)[number], { mean: number; p05: number; p95: number }>;
}
