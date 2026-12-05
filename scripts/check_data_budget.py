"""Fail if the public repository or local data directory exceeds the budget."""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_RAW_GB = 1.9
MAX_TRACKED_MB = 50.0
MAX_REPO_MB = 300.0


def directory_size(path: Path) -> int:
    if not path.exists():
        return 0
    return sum(p.stat().st_size for p in path.rglob("*") if p.is_file())


def tracked_files() -> list[Path]:
    try:
        out = subprocess.run(
            ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        return []
    return [ROOT / line for line in out.splitlines() if (ROOT / line).exists()]


def main() -> int:
    raw_gb = directory_size(ROOT / "data" / "raw") / 1e9
    tracked_mb = sum(p.stat().st_size for p in tracked_files()) / 1e6
    print(f"raw data: {raw_gb:.2f} GB (cap {MAX_RAW_GB:.2f} GB)")
    print(f"tracked files: {tracked_mb:.1f} MB (cap {MAX_REPO_MB:.0f} MB)")

    failures: list[str] = []
    if raw_gb > MAX_RAW_GB:
        failures.append(f"raw data {raw_gb:.2f} GB exceeds {MAX_RAW_GB:.2f} GB")
    for path in tracked_files():
        size_mb = path.stat().st_size / 1e6
        if size_mb > MAX_TRACKED_MB:
            failures.append(f"tracked file {path.relative_to(ROOT)} is {size_mb:.1f} MB > {MAX_TRACKED_MB} MB")
    if tracked_mb > MAX_REPO_MB:
        failures.append(f"tracked repository is {tracked_mb:.1f} MB > {MAX_REPO_MB} MB")

    if failures:
        print("FAIL")
        for failure in failures:
            print(" -", failure)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
