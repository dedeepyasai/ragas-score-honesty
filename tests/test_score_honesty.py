from math import nan

from ragas_score_honesty.score_honesty import honest_report, is_inflated


def test_no_failures():
    report = honest_report([1.0, 0.0], reported_score=0.5)
    assert (report.honest_score, report.coverage, report.failed_rows) == (0.5, 1.0, 0)
    assert not is_inflated(report)


def test_some_failures_count_as_zero():
    report = honest_report([1.0, None, nan, 0.0], reported_score=0.5)
    assert (report.honest_score, report.coverage, report.failed_rows) == (0.25, 0.5, 2)
    assert is_inflated(report)


def test_all_failed():
    report = honest_report([None, nan], reported_score=1.0)
    assert (report.honest_score, report.coverage, report.failed_rows) == (0.0, 0.0, 2)
    assert is_inflated(report)


def test_empty_scores():
    report = honest_report([], reported_score=0.0)
    assert (report.honest_score, report.coverage, report.total_rows, report.failed_rows) == (
        0.0,
        0.0,
        0,
        0,
    )
    assert not is_inflated(report)
