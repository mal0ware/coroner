"""The trimmed-bootstrap null for the best-10 share, and its known weakness."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from coroner import checks
from coroner.robust import bootstrap_share_null, trimmed_body

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def _net(name: str) -> checks.FloatArray:
    return pd.read_csv(SAMPLES / name)["net"].to_numpy(dtype=np.float64)


def test_trimmed_body_drops_both_ends() -> None:
    body = trimmed_body(np.asarray([5.0, -9.0, 1.0, 2.0, 30.0, 0.0]), 1)
    assert body.tolist() == [0.0, 1.0, 2.0, 5.0]
    with pytest.raises(ValueError):
        trimmed_body(np.asarray([1.0, 2.0, 3.0]), 1)


def test_null_logs_keep_the_mean_of_the_whole_log() -> None:
    # Trades 0, 1, 2, 3, 100: body after trimming one each end is 1, 2, 3 (mean 2),
    # shifted by mean(all) - 2 = 21.2 - 2 = 19.2, so every draw lies in 20.2 to 22.2.
    result = bootstrap_share_null(np.asarray([0.0, 1.0, 2.0, 3.0, 100.0]), 1, 200, 0)
    assert result.trimmed == 1 and result.draws == 200
    assert result.observed_share == pytest.approx(100.0 / 106.0)
    # The best of five draws from 20.2..22.2 carries about a fifth of their total.
    assert 0.19 < result.share_median < 0.21 and result.share_p < 0.01


def test_the_p_012_case_is_flagged_by_the_trimmed_bootstrap() -> None:
    values = _net("concentrated.csv")
    normal = checks.concentration_null(values, 10, "normal", 500, 0)
    plain = bootstrap_share_null(values, 10, 500, 0, trim=0)
    trimmed = bootstrap_share_null(values, 10, 500, 0)
    assert normal.share_p > 0.05  # the published weakness
    assert plain.share_p > 0.2  # a plain bootstrap copies the winners into the null
    assert trimmed.share_p < 0.01


def test_the_broad_log_is_not_flagged() -> None:
    assert bootstrap_share_null(_net("broad.csv"), 10, 500, 0).share_p > 0.05


def test_trimmed_bootstrap_mistakes_fat_tails_for_concentration() -> None:
    # Logs of Student t(3) trades have no concentration beyond their tails, yet
    # the trimmed bootstrap rejects most of them. This is why it is not a fix.
    hits = 0
    for seed in range(30):
        rng = np.random.default_rng(seed)
        values = 50.0 + 250.0 * rng.standard_t(3, size=400) / np.sqrt(3.0)
        hits += bootstrap_share_null(values, 10, 200, seed).share_p < 0.05
    assert hits >= 12
