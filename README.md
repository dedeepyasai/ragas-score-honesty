# ragas-score-honesty

A small offline test showing how failed Ragas rows can inflate a reported evaluation score.

## Problem

Ragas averages successful row scores and excludes failed rows from the average. As more rows fail, the remaining scores can make the reported average rise even though failed rows should count against the evaluation.

## What the tests prove

With 10 rows (5 exact matches and 5 mismatches), the reported score rises from 0.5 with no failures to 0.625 when q7 and q8 fail, and to 1.0 when q5 through q9 fail. Counting failed rows as zero keeps the honest score at 0.5 in all three cases. The test uses an offline metric and no LLM.

## Run

Requires Python 3.12 or newer and [uv](https://docs.astral.sh/uv/).

```sh
uv sync --locked
uv run pytest
```

## Pinned versions

- Python: 3.12+
- Ragas: `0.4.4`
- pytest: `9.2.0`
- Transitive dependency versions: pinned in [`uv.lock`](uv.lock)

## Upstream

Related Ragas issue: [#3028](https://github.com/vibrantlabsai/ragas/issues/3028).
