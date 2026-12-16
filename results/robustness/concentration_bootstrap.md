# Best-10 share: Normal null and trimmed-bootstrap null

Draws per null: 2000. Seed 0. Written by `scripts/robustness.py`.

| Log | Trades | sd | sd without best 10 | Best-10 share | Normal null: median, p | Plain bootstrap: median, p | Trimmed bootstrap: median, p |
|:--|--:|--:|--:|--:|--:|--:|--:|
| synthetic broad | 400 | 251 | 236 | 31.7% | 31.4%, 0.4873 | 31.2%, 0.4763 | 24.4%, 0.1554 |
| synthetic concentrated | 400 | 416 | 272 | 99.0% | 50.2%, 0.1159 | 94.9%, 0.4483 | 33.6%, 0.0040 |
| US market, 200-day average | 282 | 14,844 | 8,234 | 54.6% | 30.2%, 0.0115 | 54.1%, 0.4783 | 30.8%, 0.0005 |
| Ten industries, 200-day average | 3,230 | 1,735 | 1,497 | 12.8% | 4.5%, 0.0005 | 12.8%, 0.4783 | 10.1%, 0.0010 |
| Ten industries, 5-day reversal | 5,267 | 3,195 | 3,074 | 45.7% | 23.6%, 0.1844 | 45.1%, 0.4928 | 34.0%, 0.2969 |

Calibration: share of 400 logs of 400 trades, drawn with no concentration (mean 50, sd 250), whose p is below 0.05. A calibrated test gives about 5%.

| Logs drawn from | Normal null | Trimmed bootstrap |
|:--|--:|--:|
| Normal | 0.0% | 3.8% |
| Student t, 3 degrees of freedom | 8.5% | 78.8% |
