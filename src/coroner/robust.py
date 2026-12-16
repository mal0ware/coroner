"""A bootstrap null for the best-``k`` profit share, added 2026-12-16.

The Normal null in :func:`coroner.checks.concentration_null` draws its logs with
the sample standard deviation. When a few trades are huge, those trades inflate
that standard deviation, the null logs become noisy, and their best ``k`` trades
carry a large share by chance. That is why the synthetic ``concentrated`` log,
where ten trades carry 99% of the profit, gets p = 0.12 against it.

The null here is drawn from the observed trades instead of a Normal. A plain
bootstrap of all the trades would copy the huge winners into every null log and
give p near 0.5 for any log, so the ``k`` best and ``k`` worst trades are set
aside first. The null logs are ``n`` draws with replacement from the remaining
trades, shifted so their mean equals the mean of the whole log. The null keeps
the shape of the body of the log (its skew and tails, short of the extremes)
and the log's total profit, and asks whether the best ``k`` trades carry more of
that profit than ``k`` draws from the body would.

Trimming both ends narrows the spread a little, so the null is somewhat too
easy to beat. ``scripts/robustness.py`` measures how often it rejects on logs
where the null is true; see the README.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from coroner.checks import FloatArray, leave_out_best, top_share_and_to_zero


@dataclass(frozen=True)
class BootstrapShareNull:
    """Observed best-``k`` share against the trimmed-bootstrap null."""

    k: int
    trimmed: int
    draws: int
    observed_share: float
    share_median: float
    share_p95: float
    share_p: float


def trimmed_body(values: FloatArray, trim: int) -> FloatArray:
    """The trades left after removing the ``trim`` largest and ``trim`` smallest."""
    if trim < 0:
        raise ValueError("trim must not be negative")
    n = int(values.shape[0])
    if n - 2 * trim < 2:
        raise ValueError("too few trades left after trimming")
    ordered = np.sort(values)
    return np.asarray(ordered[trim : n - trim], dtype=np.float64)


def bootstrap_share_null(
    values: FloatArray,
    k: int,
    draws: int = 2000,
    seed: int = 0,
    trim: int | None = None,
) -> BootstrapShareNull:
    """One-sided p for "the best ``k`` carry more of the profit than the null".

    ``trim`` defaults to ``k``. With ``trim=0`` this is a plain bootstrap of
    the whole log, kept for comparison only.
    """
    trim = k if trim is None else trim
    n = int(values.shape[0])
    body = trimmed_body(values, trim)
    rng = np.random.default_rng(seed)
    samples = body[rng.integers(0, body.shape[0], size=(draws, n))]
    samples = samples + (float(values.mean()) - float(body.mean()))
    share, _ = top_share_and_to_zero(np.asarray(samples, dtype=np.float64), k)
    observed = leave_out_best(values, k).share
    p = _NAN if math.isnan(observed) else (1 + int(np.sum(share >= observed))) / (1 + draws)
    return BootstrapShareNull(
        k=k,
        trimmed=trim,
        draws=draws,
        observed_share=observed,
        share_median=float(np.quantile(share, 0.5, method="inverted_cdf")),
        share_p95=float(np.quantile(share, 0.95, method="inverted_cdf")),
        share_p=p,
    )


_NAN = float("nan")
