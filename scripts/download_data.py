"""Download the public datasets under a hard 1.9 GB budget.

The core profile includes the raw pure-compaction archive (1.30 GB) because it is
the only place where the mechanistic audit can check the preprocessing.  The
full Zenodo archive is never downloaded.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
MANIFESTS = ROOT / "data" / "manifests"

ZENODO = "https://zenodo.org/api/records/16732963/files/"
LEK = "https://ndownloader.figshare.com/files/"

DOWNLOADS = [
    {
        "name": "zenodo_pure_compaction.zip",
        "url": ZENODO + "Compaction%20(single)%20-%20pure.zip/content",
        "size_gb": 1.30,
        "profile": "core",
        "note": "raw pure compaction curves; gitignored",
    },
    {
        "name": "zenodo_processed.zip",
        "url": ZENODO + "Processed%20data.zip/content",
        "size_gb": 0.095,
        "profile": "core",
        "note": "RD constants, dDPC, effective density",
    },
    {
        "name": "zenodo_true_density.zip",
        "url": ZENODO + "Compaction%20(true%20density).zip/content",
        "size_gb": 0.019,
        "profile": "core",
        "note": "density-pressure preprocessed tables",
    },
    {
        "name": "zenodo_light_scattering.zip",
        "url": ZENODO + "Light%20scattering.zip/content",
        "size_gb": 0.0004,
        "profile": "core",
        "note": "particle size",
    },
    {
        "name": "zenodo_sieving.zip",
        "url": ZENODO + "Sieving.zip/content",
        "size_gb": 0.00001,
        "profile": "core",
        "note": "particle size",
    },
    {
        "name": "zenodo_particle_crushing.zip",
        "url": ZENODO + "Particle%20crushing.zip/content",
        "size_gb": 0.0026,
        "profile": "core",
        "note": "particle mechanics",
    },
    {
        "name": "zenodo_sem.zip",
        "url": ZENODO + "Scanning%20electron%20microscopy.zip/content",
        "size_gb": 0.025,
        "profile": "core",
        "note": "morphology",
    },
    {
        "name": "lek/laboratory.csv",
        "url": LEK + "30966250",
        "size_gb": 0.00029,
        "profile": "core",
        "note": "Lek laboratory data",
    },
    {
        "name": "lek/process.csv",
        "url": LEK + "30874192",
        "size_gb": 0.00026,
        "profile": "core",
        "note": "Lek extracted process features",
    },
    {
        "name": "lek/normalization.csv",
        "url": LEK + "30874189",
        "size_gb": 0.00001,
        "profile": "core",
        "note": "Lek normalization factors",
    },
    {
        "name": "lek/process_time_series.zip",
        "url": LEK + "30874219",
        "size_gb": 0.030,
        "profile": "core",
        "note": "Lek 10-second trajectories",
    },
    {
        "name": "fdt/fdt_dataverse.zip",
        "url": "https://dataverse.harvard.edu/api/access/dataset/:persistentId?persistentId=doi:10.7910/DVN/TUSJYB",
        "size_gb": 0.00027,
        "profile": "core",
        "note": "FDT formulations (CC0)",
    },
    {
        "name": "benchmark/natcommun_source.xlsx",
        "url": "https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-026-71204-6/MediaObjects/41467_2026_71204_MOESM8_ESM.xlsx",
        "size_gb": 0.0043,
        "profile": "core",
        "note": "published benchmark",
    },
]

RIGA = [
    {"id": 1004, "name": "F_50-50"},
    {"id": 1005, "name": "F_0-100"},
    {"id": 1006, "name": "F_25-75"},
    {"id": 1008, "name": "F_75-25"},
    {"id": 1009, "name": "F_100-0"},
    {"id": 1007, "name": "ReadMe"},
]


def download(url: str, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.stat().st_size > 0:
        print(f"skip {path.relative_to(ROOT)} ({path.stat().st_size / 1e6:.1f} MB)")
        return
    print(f"download {url}\n      -> {path.relative_to(ROOT)}")
    request = urllib.request.Request(url, headers={"User-Agent": "pharma-intel/0.1"})
    with urllib.request.urlopen(request, timeout=120) as response, path.open("wb") as out:
        while chunk := response.read(1024 * 1024):
            out.write(chunk)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-gb", type=float, default=1.9)
    parser.add_argument("--profile", choices=["core"], default="core")
    args = parser.parse_args()

    planned = sum(item["size_gb"] for item in DOWNLOADS if item["profile"] == args.profile)
    planned += sum(0.000015 for _ in RIGA)
    if planned > args.max_gb:
        print(f"Refusing: planned {planned:.2f} GB > cap {args.max_gb:.2f} GB")
        return 2

    for item in DOWNLOADS:
        if item["profile"] == args.profile:
            download(item["url"], RAW / item["name"])
    for item in RIGA:
        download(
            f"https://dataverse.rsu.lv/api/access/datafile/{item['id']}",
            RAW / "riga" / str(item["id"]),
        )

    MANIFESTS.mkdir(parents=True, exist_ok=True)
    log = {
        "profile": args.profile,
        "planned_gb": planned,
        "max_gb": args.max_gb,
        "files": [
            {"name": item["name"], "url": item["url"], "size_gb": item["size_gb"]}
            for item in DOWNLOADS
            if item["profile"] == args.profile
        ],
    }
    (MANIFESTS / "download_log.json").write_text(json.dumps(log, indent=2) + "\n")
    print(f"Done. Planned {planned:.2f} GB; cap {args.max_gb:.2f} GB.")
    print("Next: uv run python scripts/prepare_data.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
