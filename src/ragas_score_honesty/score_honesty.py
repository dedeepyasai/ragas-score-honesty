from dataclasses import dataclass
from math import isnan
from typing import Sequence


@dataclass(frozen=True)
class ScoreReport:
    reported_score: float
    honest_score: float
    coverage: float
    total_rows: int
    failed_rows: int


def honest_report(
    per_row_scores: Sequence[float | None], reported_score: float
) -> ScoreReport:
    total_rows = len(per_row_scores)
    valid_scores = [
        score for score in per_row_scores if score is not None and not isnan(score)
    ]
    failed_rows = total_rows - len(valid_scores)
    honest_score = sum(valid_scores) / total_rows if total_rows else 0.0
    coverage = len(valid_scores) / total_rows if total_rows else 0.0
    return ScoreReport(
        reported_score, honest_score, coverage, total_rows, failed_rows
    )


def is_inflated(report: ScoreReport) -> bool:
    return report.reported_score > report.honest_score + 1e-9
