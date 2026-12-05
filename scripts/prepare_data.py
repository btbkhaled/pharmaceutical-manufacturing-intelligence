"""Prepare compact, analysis-ready tables from the public raw datasets.

Run with:
    uv run python scripts/prepare_data.py

Raw archives stay in ``data/raw`` (gitignored).  The processed tables in
``data/processed`` are small enough to be regenerated quickly and are the only
data committed to the public repository.
"""

from __future__ import annotations

import contextlib
import csv
import hashlib
import io
import json
import re
import zipfile
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from pharma_intel.config import DATA_INTERIM, DATA_MANIFESTS, DATA_PROCESSED, DATA_RAW
from pharma_intel.data import snake_case

FDT_ZIP = DATA_RAW / "fdt" / "fdt_dataverse.zip"
LEK_LAB = DATA_RAW / "lek" / "laboratory.csv"
LEK_PROC = DATA_RAW / "lek" / "process.csv"
RIGA_DIR = DATA_RAW / "riga"
ZENODO_PROCESSED = DATA_RAW / "zenodo_processed.zip"
ZENODO_TRUE_DENSITY = DATA_RAW / "zenodo_true_density.zip"
BENCHMARK_XLSX = DATA_RAW / "benchmark" / "natcommun_source.xlsx"
LIGHT_SCATTERING = DATA_INTERIM / "zenodo_particles" / "Light scattering" / (
    "LS PSD - MCC - DCPD - STARCH.xlsx"
)

EXCIPIENT_RAW_COLUMNS = [
    "Microcrystalline Cellulose",
    "Mannitol",
    "Magnesium Stearate",
    "Talc",
    "Sodium croscarmellose",
    "Aspartame",
    "Hydroxypropyl Cellulose (HPC)",
    "Gum",
    "Chitosan",
    "Sodium saccharin",
    "Sodium lauryl sulfate(SLS)",
    "Sodium stearyl fumarate ",
    "Polyvinylpyrrolidone (Crospovidone)",
    "Sodium starch glycolate",
    "polyvinyl acetate",
    "Lactose",
    "Colloidal silicon dioxide (Aerosil)",
    "Citric acid",
    "Menthol",
    "B-cyclodextrin",
    "Stevia leaf Powder ",
    "Clove oil ",
    "Starch",
    "sodium bicarbonate (NaHCO3)",
    "Plantago ovata",
    "Pharmaburst",
    "parteck",
    "Polyethylene Glycol",
    "Eudragit EPO",
    "Precirol",
    "acesulfame potassium",
    "Polacrilin Potassium",
    "Acryflow-L",
    "Indion",
    "Lubritose",
    "Sucralose",
    "Silicon dioxide",
    "Neotame",
    "Sucrose",
    "Ocimum sanctum seed powder",
    "Agar",
    "Calcium carbonate",
    "Sodium Saccharine ",
    "Prosolv ODT",
    "Cellactose",
    "Quinoline yellow lake",
    "Aerosol",
    "Sodium behenate",
    "dibasic calcium phosphate",
    "Mucilage powder",
    "GNSP",
    "Ludipress",
    "Kaolin",
    "Methyl paraben",
    "Camphor",
    "CPE",
]

MONTHS = {
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "maj": 5,
    "jun": 6,
    "jul": 7,
    "avg": 8,
    "sep": 9,
    "okt": 10,
    "nov": 11,
    "dec": 12,
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def prepare_fdt() -> pd.DataFrame:
    """Clean the 1,982-formulation FDT dataset and recover API names."""
    with zipfile.ZipFile(FDT_ZIP) as zf:
        data_member = "Data/final Data All Exipients.tab/final Data All Exipients.tab"
        api_member = "Data/API_List.csv/Active Pharmaceutical Ingredient List"
        df = pd.read_csv(io.BytesIO(zf.read(data_member)), sep="\t", low_memory=False)
        api = pd.read_csv(io.BytesIO(zf.read(api_member)), encoding="latin-1")

    # Recover API identity from the molecular descriptors.  The main table does
    # not carry an API name, but the companion API list provides the exact
    # descriptor tuple for every API.
    api = api.rename(
        columns={
            "Molecular Weight( g/mol)": "Molecular Weight",
            "Topological surface area( A^2)": "Topological surface area",
        }
    )
    descriptor_cols = [
        "Molecular Weight",
        "XLogP3-AA",
        "Hydrogen Bond Donor Count",
        "Hydrogen Bond Acceptor Count",
        "Rotational bond count",
        "Topological surface area",
        "Heavy atom count",
        "Complexity",
        "LogS",
    ]
    for col in ["Molecular Weight", "Topological surface area"]:
        api[col] = pd.to_numeric(
            api[col].astype(str).str.replace(",", ".", regex=False), errors="coerce"
        )

    left = df.copy()
    right = api[["API", *descriptor_cols]].drop_duplicates().copy()
    for col in descriptor_cols:
        left[col] = pd.to_numeric(left[col], errors="coerce").round(3)
        right[col] = pd.to_numeric(right[col], errors="coerce").round(3)
    df = left.merge(right, on=descriptor_cols, how="left")
    df = df.rename(columns={"API": "api_name"})

    # A few rows differ only by rounding in the published descriptors.  Map
    # them to the nearest API in standardised descriptor space and flag the
    # imputation so the data card can disclose it.
    missing = df["api_name"].isna()
    if missing.any() and len(right):
        scale = right[descriptor_cols].std(ddof=0).replace(0, 1.0)
        ref = ((right[descriptor_cols] - right[descriptor_cols].mean()) / scale).to_numpy(float)
        query = ((df.loc[missing, descriptor_cols] - right[descriptor_cols].mean()) / scale).to_numpy(float)
        labels = right["API"].to_numpy()
        nearest = []
        for row in query:
            dist = ((ref - row) ** 2).sum(axis=1)
            nearest.append(labels[int(np.argmin(dist))])
        df.loc[missing, "api_name"] = nearest
        df["api_name_imputed"] = missing
    else:
        df["api_name_imputed"] = False

    # Human-readable columns -> snake_case.
    rename = {
        "Molecular Weight": "mw",
        "XLogP3-AA": "xlogp",
        "Hydrogen Bond Donor Count": "hbd",
        "Hydrogen Bond Acceptor Count": "hba",
        "Rotational bond count": "rot_bonds",
        "Topological surface area": "tpsa",
        "Heavy atom count": "heavy_atoms",
        "Complexity": "complexity",
        "LogS": "logs",
        "DOSE": "dose_mg",
        "Weight(mg)": "tablet_weight_mg",
        "Bulk Density": "bulk_density",
        "Tapped Density": "tapped_density",
        "Carrs Compressibility Index": "carr_index",
        "Hausner Ratio": "hausner_ratio",
        "Angle of Repose": "angle_of_repose",
        "Thickness": "thickness_mm",
        "Wetting time": "wetting_time",
        "HARDNESS": "hardness",
        "FRIABILITY": "friability",
        "Drug content": "drug_content",
        "Water absorption ratio": "water_absorption",
        "DISINTEGRATION_TIME": "disintegration",
    }
    df = df.rename(columns=rename)

    exc_rename = {name: f"exc_{snake_case(name)}" for name in EXCIPIENT_RAW_COLUMNS}
    df = df.rename(columns=exc_rename)
    exc_cols = list(exc_rename.values())

    for col in exc_cols + ["dose_mg", "tablet_weight_mg"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0).clip(lower=0.0)

    weight = df["tablet_weight_mg"].replace(0, np.nan)
    df["api_fraction"] = (df["dose_mg"] / weight).clip(0, 1)
    exc_sum = df[exc_cols].sum(axis=1)
    df["excipient_fraction"] = (exc_sum / weight).clip(0, 1)
    df["other_fraction"] = (1 - df["api_fraction"] - df["excipient_fraction"]).clip(0, 1)
    df["n_excipients"] = (df[exc_cols] > 0).sum(axis=1)
    df["has_powder_data"] = (
        (df["bulk_density"] > 0) & (df["tapped_density"] > 0) & (df["angle_of_repose"] > 0)
    )

    # Zeros in the physical-property block are missing codes, not measurements.
    for col in ["bulk_density", "tapped_density", "thickness_mm", "angle_of_repose"]:
        df.loc[df[col] <= 0, col] = np.nan
    df.loc[df["bulk_density"] > 2.0, "bulk_density"] = np.nan
    df.loc[df["tapped_density"] > 5.0, "tapped_density"] = np.nan
    df.loc[df["angle_of_repose"] > 90.0, "angle_of_repose"] = np.nan
    df.loc[df["thickness_mm"] > 20.0, "thickness_mm"] = np.nan

    df = df.dropna(subset=["hardness", "friability", "disintegration"]).copy()
    df = df[(df["hardness"] > 0) & (df["friability"] >= 0) & (df["disintegration"] > 0)]
    df["friability"] = df["friability"].clip(0, 100)
    df["hardness"] = df["hardness"].clip(lower=0.01)
    df["disintegration"] = df["disintegration"].clip(lower=0.1)

    df["hardness_unit"] = "reported_unspecified"
    df["source_type"] = "literature_curated"
    df["dataset_id"] = "fdt_2023"
    df = df.reset_index(drop=True)
    df.to_parquet(DATA_PROCESSED / "fdt_clean.parquet", index=False)
    return df


def _parse_month(value: str) -> pd.Timestamp:
    token = str(value).strip().lower().replace(".", "")
    month = MONTHS.get(token[:3], 1)
    year = 2000 + int(token[-2:])
    return pd.Timestamp(year=year, month=month, day=1)


def prepare_lek() -> pd.DataFrame:
    lab = pd.read_csv(LEK_LAB, sep=";")
    proc = pd.read_csv(LEK_PROC, sep=";")
    proc = proc.drop(
        columns=[
            c
            for c in [
                "Drug release average (%)",
                "Drug release min (%)",
                "Residual solvent",
                "Total impurities",
                "Impurity O",
                "Impurity L",
            ]
            if c in proc.columns
        ]
    )
    df = lab.merge(proc, on=["batch", "code"], how="inner", validate="one_to_one")
    df["date"] = df["start"].map(_parse_month)
    df = df.rename(columns={c: snake_case(c) for c in df.columns})
    df["strength"] = df["strength"].astype(str)
    df["source_type"] = "real_production"
    df["dataset_id"] = "lek_2022"
    df = df.sort_values(["date", "batch"]).reset_index(drop=True)
    df.to_parquet(DATA_PROCESSED / "lek_clean.parquet", index=False)
    return df


def _read_riga_file(path: Path) -> pd.DataFrame:
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))
    if not rows:
        raise ValueError(f"Empty Riga file: {path}")
    header = rows[0]
    formulation = header[0].replace("F ", "F").strip()
    match = re.search(r"F\s*(\d+)-(\d+)", header[0])
    if not match:
        raise ValueError(f"Cannot parse formulation: {header[0]}")
    mcc, dcpa = int(match.group(1)), int(match.group(2))
    rep_values = header[2:7]
    records: list[dict[str, object]] = []
    for rep_idx, rep in enumerate(rep_values):
        counts: dict[str, int] = {}
        rec: dict[str, object] = {
            "formulation": formulation,
            "mcc_fraction": mcc / 100.0,
            "dcpa_fraction": dcpa / 100.0,
            "replicate": rep,
        }
        for row in rows[1:]:
            var = row[0]
            counts[var] = counts.get(var, 0) + 1
            key = snake_case(var)
            if counts[var] > 1:
                key = f"{key}_{counts[var]}"
            raw = row[2 + rep_idx] if len(row) > 2 + rep_idx else ""
            try:
                rec[key] = float(str(raw).replace(",", "."))
            except ValueError:
                rec[key] = np.nan
        records.append(rec)
    return pd.DataFrame(records)


def prepare_riga() -> pd.DataFrame:
    frames = [
        _read_riga_file(path)
        for path in sorted(RIGA_DIR.glob("10*"))
        if path.name != "1007"
    ]
    df = pd.concat(frames, ignore_index=True)
    df["source_type"] = "real_experimental"
    df["dataset_id"] = "riga_2025"
    df.to_parquet(DATA_PROCESSED / "riga_clean.parquet", index=False)
    return df


def _parse_true_density() -> pd.DataFrame:
    with zipfile.ZipFile(ZENODO_TRUE_DENSITY) as zf:
        member = "Compaction (true density)/Preprocessed data/Density vs Pressure - MCC.csv"
        _ = zf.read(member)  # ensure the archive is readable
    with zipfile.ZipFile(ZENODO_PROCESSED) as zf:
        member = "Processed data/Effective true density/Effective true densities.tab"
        text = zf.read(member).decode("utf-8-sig")
    records: list[dict[str, object]] = []
    for line in text.splitlines()[1:]:
        tokens = [token.strip() for token in line.split("\t") if token.strip()]
        if len(tokens) < 4:
            continue
        try:
            mcc, dcpd, pgs, rho = map(float, tokens[:4])
        except ValueError:
            continue
        records.append({"mcc_fraction": mcc / 100, "dcpd_fraction": dcpd / 100,
                        "pgs_fraction": pgs / 100, "true_density": rho})
    return pd.DataFrame(records)


def _composition_from_filename(name: str) -> tuple[float, float, float, str]:
    stem = name.replace("Density vs Pressure - ", "").replace(".csv", "").strip()
    geometry = "11.28 mm"
    if "6mm" in stem:
        geometry = "6 mm"
        stem = stem.replace("6mm", "").strip()
    stem = stem.replace("SEPISTAB", "PGS").replace("SEP", "PGS").replace("STARCH", "PGS")
    if stem == "MCC":
        return 1.0, 0.0, 0.0, geometry
    if stem == "DCPD":
        return 0.0, 1.0, 0.0, geometry
    if stem == "PGS":
        return 0.0, 0.0, 1.0, geometry
    if "MCC-DCPD-PGS" in stem:
        parts = [int(x) for x in re.findall(r"\d+", stem.split("MCC-DCPD-PGS")[-1])]
        if len(parts) >= 3:
            return parts[0] / 100, parts[1] / 100, parts[2] / 100, geometry
    if "MCC-DCPD" in stem and "PGS" not in stem:
        tail = stem.split("MCC-DCPD")[-1].strip().replace("-", " ")
        parts = [int(x) for x in re.findall(r"\d+", tail)]
        if len(parts) >= 2:
            return parts[0] / 100, parts[1] / 100, 0.0, geometry
    if "MCC-PGS" in stem:
        parts = [int(x) for x in re.findall(r"\d+", stem.split("MCC-PGS")[-1])]
        if len(parts) >= 2:
            return parts[0] / 100, 0.0, parts[1] / 100, geometry
    if "DCPD-PGS" in stem:
        parts = [int(x) for x in re.findall(r"\d+", stem.split("DCPD-PGS")[-1])]
        if len(parts) >= 2:
            return 0.0, parts[0] / 100, parts[1] / 100, geometry
    raise ValueError(f"Cannot parse composition from {name}")


def _fit_heckel(pressure: np.ndarray, density: np.ndarray, rho_true: float) -> dict[str, float]:
    rel = density / rho_true
    mask = np.isfinite(rel) & np.isfinite(pressure) & (pressure > 0.5) & (rel > 0.02) & (rel < 0.995)
    if mask.sum() < 8:
        return {"heckel_k": np.nan, "heckel_a": np.nan, "heckel_r2": np.nan,
                "pressure_min": np.nan, "pressure_max": np.nan, "n_points": int(mask.sum())}
    p = pressure[mask]
    y = np.log(1.0 / (1.0 - rel[mask]))
    slope, intercept = np.polyfit(p, y, 1)
    pred = slope * p + intercept
    ss_res = float(np.sum((y - pred) ** 2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else np.nan
    return {
        "heckel_k": float(slope),
        "heckel_a": float(intercept),
        "heckel_r2": float(r2),
        "pressure_min": float(p.min()),
        "pressure_max": float(p.max()),
        "n_points": int(mask.sum()),
    }


def prepare_zenodo() -> tuple[pd.DataFrame, pd.DataFrame]:
    true_density = _parse_true_density()
    with zipfile.ZipFile(ZENODO_TRUE_DENSITY) as zf:
        members = [
            m for m in zf.namelist()
            if m.startswith("Compaction (true density)/Preprocessed data/") and m.endswith(".csv")
        ]
        frames = []
        for member in members:
            name = Path(member).name
            mcc, dcpd, pgs, geometry = _composition_from_filename(name)
            raw = pd.read_csv(io.BytesIO(zf.read(member)), header=None)
            if raw.shape[1] < 2:
                continue
            raw = raw.iloc[:, :3]
            raw.columns = ["density", "pressure", "punch_deformation"][: raw.shape[1]]
            raw["formulation_id"] = name.replace("Density vs Pressure - ", "").replace(".csv", "")
            raw["mcc_fraction"] = mcc
            raw["dcpd_fraction"] = dcpd
            raw["pgs_fraction"] = pgs
            raw["geometry"] = geometry
            frames.append(raw)
    curves = pd.concat(frames, ignore_index=True)
    curves = curves.replace([np.inf, -np.inf], np.nan).dropna(subset=["density", "pressure"])

    curves.to_parquet(DATA_PROCESSED / "zenodo_curves.parquet", index=False)

    rows: list[dict[str, object]] = []
    for fid, group in curves.groupby("formulation_id", sort=False):
        mcc = float(group["mcc_fraction"].iloc[0])
        dcpd = float(group["dcpd_fraction"].iloc[0])
        pgs = float(group["pgs_fraction"].iloc[0])
        geometry = str(group["geometry"].iloc[0])
        match = true_density[
            np.isclose(true_density["mcc_fraction"], mcc)
            & np.isclose(true_density["dcpd_fraction"], dcpd)
            & np.isclose(true_density["pgs_fraction"], pgs)
        ]
        rho = float(match["true_density"].iloc[0]) if len(match) else np.nan
        fit = _fit_heckel(
            group["pressure"].to_numpy(float),
            group["density"].to_numpy(float),
            rho,
        )
        rows.append({
            "formulation_id": fid,
            "mcc_fraction": mcc,
            "dcpd_fraction": dcpd,
            "pgs_fraction": pgs,
            "geometry": geometry,
            "true_density": rho,
            "n_measurements": len(group),
            **fit,
        })
    formulations = pd.DataFrame(rows)
    formulations.to_parquet(DATA_PROCESSED / "zenodo_formulations.parquet", index=False)

    with zipfile.ZipFile(ZENODO_PROCESSED) as zf:
        member = "Processed data/Single/Ryshkewitch-Duckworth constants.csv"
        rd = pd.read_csv(io.BytesIO(zf.read(member)))
    rd = rd.rename(
        columns={
            "wt% MCC": "mcc_fraction",
            "wt% DCPD": "dcpd_fraction",
            "wt% PGS": "pgs_fraction",
            "Diametrical σ̄[MPa]": "sigma0_diam",
            "Diametrical k_b [-]": "kb_diam",
            "Axial σ̄[MPa]": "sigma0_axial",
            "Axial k_b [-]": "kb_axial",
        }
    )
    for col in ["mcc_fraction", "dcpd_fraction", "pgs_fraction"]:
        rd[col] = rd[col] / 100.0
    rd["source_type"] = "real_experimental"
    rd["dataset_id"] = "zenodo_2025"
    rd.to_parquet(DATA_PROCESSED / "zenodo_rd_constants.parquet", index=False)
    return formulations, rd


def prepare_particles() -> pd.DataFrame:
    if not LIGHT_SCATTERING.exists():
        return pd.DataFrame()
    raw = pd.read_excel(LIGHT_SCATTERING, header=None)
    labels = {str(raw.iloc[i, 0]).strip(): i for i in range(len(raw))}
    samples = raw.iloc[2, 1:8].tolist()
    rows: list[dict[str, object]] = []
    for material, cols in {"MCC": [0, 1, 2], "DCPD": [3, 4, 5], "PGS": [6]}.items():
        for label, key in [("Dx (10)", "d10"), ("Dx (50)", "d50"), ("Dx (90)", "d90")]:
            idx = labels[label]
            values = []
            for c in cols:
                with contextlib.suppress(TypeError, ValueError):
                    values.append(float(raw.iloc[idx, 1 + c]))
            rows.append({
                "material": material,
                "metric": key,
                "value_um": float(np.mean(values)) if values else np.nan,
                "n_samples": len(values),
                "sample_names": "|".join(str(samples[c]) for c in cols),
            })
    long = pd.DataFrame(rows)
    wide = long.pivot(index="material", columns="metric", values="value_um").reset_index()
    wide["span"] = (wide["d90"] - wide["d10"]) / wide["d50"]
    wide.to_csv(DATA_PROCESSED / "particle_properties.csv", index=False)
    return wide


def prepare_benchmark() -> pd.DataFrame:
    if not BENCHMARK_XLSX.exists():
        return pd.DataFrame()
    fig3 = pd.read_excel(BENCHMARK_XLSX, sheet_name="Fig 3", header=None)
    data = fig3.iloc[2:, :7].copy()
    data.columns = ["porosity_pred", "porosity_meas", "porosity_std", "blank",
                    "tensile_pred", "tensile_meas", "tensile_std"]
    data = data.drop(columns=["blank"]).apply(pd.to_numeric, errors="coerce").dropna()
    long = pd.concat(
        [
            pd.DataFrame({
                "target": "porosity",
                "predicted": data["porosity_pred"],
                "measured": data["porosity_meas"],
                "std": data["porosity_std"],
            }),
            pd.DataFrame({
                "target": "tensile_strength_mpa",
                "predicted": data["tensile_pred"],
                "measured": data["tensile_meas"],
                "std": data["tensile_std"],
            }),
        ],
        ignore_index=True,
    )
    long.to_csv(DATA_PROCESSED / "benchmark_validation.csv", index=False)

    sim = pd.read_excel(BENCHMARK_XLSX, sheet_name="Supp Fig 41", header=None)
    block = sim.iloc[2:, 1:7].copy()
    block.columns = ["dwell_time_ms", "pre_comp_pressure_mpa", "main_comp_pressure_mpa",
                     "elastic_recovery_pct", "tensile_strength_mpa", "porosity"]
    block = block.apply(pd.to_numeric, errors="coerce").dropna()
    block.to_csv(DATA_PROCESSED / "benchmark_simulation.csv", index=False)
    return long


def write_manifests() -> None:
    DATA_MANIFESTS.mkdir(parents=True, exist_ok=True)
    datasets = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "budget_gb": 1.9,
        "datasets": [
            {
                "id": "lek_2022",
                "name": "Lek Pharmaceuticals — 1,005 production batches",
                "doi": "10.6084/m9.figshare.c.5645578",
                "license": "Article CC BY 4.0; Figshare record has no explicit licence",
                "source_type": "real_production",
                "raw_files": ["data/raw/lek/laboratory.csv", "data/raw/lek/process.csv",
                              "data/raw/lek/normalization.csv", "data/raw/lek/process_time_series.zip"],
            },
            {
                "id": "zenodo_2025",
                "name": "Characterisation data of common pharmaceutical excipient powders and tablets",
                "doi": "10.5281/zenodo.16732963",
                "license": "CC BY 4.0",
                "source_type": "real_experimental",
                "raw_files": ["data/raw/zenodo_pure_compaction.zip",
                              "data/raw/zenodo_processed.zip",
                              "data/raw/zenodo_true_density.zip"],
            },
            {
                "id": "fdt_2023",
                "name": "Pre-formulation tests on fast disintegrating tablets (FDT)",
                "doi": "10.7910/DVN/TUSJYB",
                "license": "CC0 1.0",
                "source_type": "literature_curated",
                "raw_files": ["data/raw/fdt/fdt_dataverse.zip"],
            },
            {
                "id": "riga_2025",
                "name": "Direct compression of lubricated MCC / CaHPO4 mixtures",
                "doi": "10.48510/fk2/mfmndr",
                "license": "CC BY 4.0",
                "source_type": "real_experimental",
                "raw_files": ["data/raw/riga"],
            },
            {
                "id": "natcommun_2026",
                "name": "Digital formulator and self-driving tableting data factory — source data",
                "doi": "10.1038/s41467-026-71204-6",
                "license": "Source Data CC BY 4.0; full repository CC BY-NC",
                "source_type": "published_benchmark",
                "raw_files": ["data/raw/benchmark/natcommun_source.xlsx"],
            },
        ],
    }
    (DATA_MANIFESTS / "datasets.json").write_text(json.dumps(datasets, indent=2) + "\n")

    audit = {
        "generated_at": datasets["generated_at"],
        "fdt_rows": int(len(pd.read_parquet(DATA_PROCESSED / "fdt_clean.parquet"))),
        "lek_rows": int(len(pd.read_parquet(DATA_PROCESSED / "lek_clean.parquet"))),
        "riga_rows": int(len(pd.read_parquet(DATA_PROCESSED / "riga_clean.parquet"))),
        "zenodo_formulations": int(len(pd.read_parquet(DATA_PROCESSED / "zenodo_formulations.parquet"))),
    }
    (DATA_MANIFESTS / "phase0_audit.json").write_text(json.dumps(audit, indent=2) + "\n")


def main() -> None:
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    fdt = prepare_fdt()
    lek = prepare_lek()
    riga = prepare_riga()
    zenodo, rd = prepare_zenodo()
    particles = prepare_particles()
    benchmark = prepare_benchmark()
    write_manifests()
    print(f"FDT: {len(fdt)} rows")
    print(f"Lek: {len(lek)} rows")
    print(f"Riga: {len(riga)} rows")
    print(f"Zenodo formulations: {len(zenodo)} rows; RD constants: {len(rd)} rows")
    print(f"Particles: {len(particles)} rows")
    print(f"Benchmark: {len(benchmark)} rows")
    print(f"Processed data: {DATA_PROCESSED}")


if __name__ == "__main__":
    main()
