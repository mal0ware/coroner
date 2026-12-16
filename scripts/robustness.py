"""Bootstrap null for the best-10 share, beside the Normal null.

Writes ``results/robustness/concentration_bootstrap.md``. Uses only the
committed logs and samples, and seeded synthetic logs for the calibration rows.

    uv run python scripts/robustness.py [--fast]
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from coroner import checks
from coroner.robust import bootstrap_share_null

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "robustness" / "concentration_bootstrap.md"
LOGS = {
    "synthetic broad": ROOT / "samples" / "broad.csv",
    "synthetic concentrated": ROOT / "samples" / "concentrated.csv",
    "US market, 200-day average": ROOT / "logs" / "market_ma200.csv",
    "Ten industries, 200-day average": ROOT / "logs" / "industry_ma200.csv",
    "Ten industries, 5-day reversal": ROOT / "logs" / "industry_reversal.csv",
}
K = 10


def _calibration(kind: str, logs: int, draws: int) -> tuple[float, float]:
    """Share of null-true logs with p < 0.05, for the Normal and bootstrap nulls."""
    normal_hits = boot_hits = 0
    for seed in range(logs):
        rng = np.random.default_rng(10_000 + seed)
        if kind == "normal":
            values = rng.normal(50.0, 250.0, size=400)
        else:
            values = 50.0 + 250.0 * rng.standard_t(3, size=400) / np.sqrt(3.0)
        normal_hits += checks.concentration_null(values, K, "normal", draws, seed).share_p < 0.05
        boot_hits += bootstrap_share_null(values, K, draws, seed).share_p < 0.05
    return normal_hits / logs, boot_hits / logs


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fast", action="store_true")
    args = parser.parse_args()
    draws = 500 if args.fast else 2000
    logs = 100 if args.fast else 400

    lines = [
        "# Best-10 share: Normal null and trimmed-bootstrap null",
        "",
        f"Draws per null: {draws}. Seed 0. Written by `scripts/robustness.py`.",
        "",
        "| Log | Trades | sd | sd without best 10 | Best-10 share | Normal null: median, p "
        "| Plain bootstrap: median, p | Trimmed bootstrap: median, p |",
        "|:--|--:|--:|--:|--:|--:|--:|--:|",
    ]
    for name, path in LOGS.items():
        values = pd.read_csv(path)["net"].to_numpy(dtype=np.float64)
        normal = checks.concentration_null(values, K, "normal", draws, 0)
        plain = bootstrap_share_null(values, K, draws, 0, trim=0)
        trimmed = bootstrap_share_null(values, K, draws, 0)
        sd = values.std(ddof=1)
        sd_rest = np.sort(values)[:-K].std(ddof=1)
        lines.append(
            f"| {name} | {values.size:,} | {sd:,.0f} | {sd_rest:,.0f} "
            f"| {trimmed.observed_share:.1%} "
            f"| {normal.share_median:.1%}, {normal.share_p:.4f} "
            f"| {plain.share_median:.1%}, {plain.share_p:.4f} "
            f"| {trimmed.share_median:.1%}, {trimmed.share_p:.4f} |"
        )
    lines += [
        "",
        f"Calibration: share of {logs} logs of 400 trades, drawn with no concentration "
        "(mean 50, sd 250), whose p is below 0.05. A calibrated test gives about 5%.",
        "",
        "| Logs drawn from | Normal null | Trimmed bootstrap |",
        "|:--|--:|--:|",
    ]
    for kind, label in (("normal", "Normal"), ("t3", "Student t, 3 degrees of freedom")):
        normal_rate, boot_rate = _calibration(kind, logs, draws)
        lines.append(f"| {label} | {normal_rate:.1%} | {boot_rate:.1%} |")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
