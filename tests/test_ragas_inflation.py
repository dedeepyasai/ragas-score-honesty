import typing as t
from dataclasses import dataclass, field

import pytest
from ragas import EvaluationDataset, evaluate
from ragas.dataset_schema import SingleTurnSample
from ragas.metrics.base import MetricType, SingleTurnMetric

from ragas_score_honesty.score_honesty import honest_report, is_inflated


@dataclass
class FlakyExactMatch(SingleTurnMetric):
    name: str = "flaky_exact"
    fail_on: t.Set[str] = field(default_factory=set)
    _required_columns: t.Dict[MetricType, t.Set[str]] = field(
        default_factory=lambda: {
            MetricType.SINGLE_TURN: {"user_input", "response", "reference"}
        }
    )

    def init(self, run_config):
        pass

    async def _single_turn_ascore(self, sample, callbacks):
        if sample.user_input in self.fail_on:
            raise TimeoutError("judge timed out")
        return float(sample.response == sample.reference)


@pytest.mark.parametrize(
    ("fail_on", "expected_reported", "expected_failed_rows"),
    [
        pytest.param(set(), 0.5, 0, id="no-failures"),
        pytest.param({"q7", "q8"}, 0.625, 2, id="two-failures"),
        pytest.param({f"q{i}" for i in range(5, 10)}, 1.0, 5, id="five-failures"),
    ],
)
def test_ragas_drops_failed_rows_from_reported_average(
    fail_on: t.Set[str], expected_reported: float, expected_failed_rows: int
):
    rows = [
        SingleTurnSample(
            user_input=f"q{i}",
            response="correct" if i < 5 else "wrong",
            reference="correct",
        )
        for i in range(10)
    ]
    result = evaluate(
        EvaluationDataset(samples=rows),
        metrics=[FlakyExactMatch(fail_on=fail_on)],
        show_progress=False,
    )

    per_row_scores = result["flaky_exact"]
    # Private: __getitem__ gives row scores; _repr_dict stores Ragas' reported aggregate.
    reported_score = result._repr_dict["flaky_exact"]
    report = honest_report(per_row_scores, reported_score)

    assert report.reported_score == pytest.approx(expected_reported)
    assert report.honest_score == pytest.approx(0.5)
    assert report.failed_rows == expected_failed_rows
    assert is_inflated(report) is (expected_failed_rows > 0)
