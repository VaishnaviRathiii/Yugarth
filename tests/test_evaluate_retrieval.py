from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pytest

from evaluation.evaluate_retrieval import (
    calculate_dcg,
    evaluate_query,
)


class FakeRetriever:
    def __init__(self, results):
        self.results = results

    def search(self, query, top_k):
        return self.results[:top_k]


def make_query(judgments=None, returned_count=3):
    if judgments is None:
        judgments = [
            ["A", "relevant"],
            ["B", "partial"],
            ["C", "irrelevant"],
        ]

    return {
        "query_id": "TEST",
        "query": "test query",
        "returned_count": returned_count,
        "judgments": judgments,
    }


def make_results(ids):
    return [
        {"id": record_id, "score": 0.9 - index * 0.1}
        for index, record_id in enumerate(ids)
    ]


def test_calculate_dcg():
    result = calculate_dcg(["relevant", "partial", "irrelevant"])
    assert result == pytest.approx(2 + 1 / 1.584962500721156)


def test_evaluate_query_accepts_correct_ranking():
    query = make_query()
    retriever = FakeRetriever(make_results(["A", "B", "C"]))

    result = evaluate_query(retriever, query)

    assert result["strict_precision"] == pytest.approx(1 / 3)
    assert result["inclusive_precision"] == pytest.approx(2 / 3)
    assert result["ndcg"] == pytest.approx(1.0)


def test_evaluate_query_scores_different_ranking():
    query = make_query()
    retriever = FakeRetriever(make_results(["B", "A", "C"]))

    result = evaluate_query(retriever, query)

    assert result["actual_grades"] == [
        "partial", "relevant", "irrelevant"
    ]
    assert result["strict_precision"] == pytest.approx(1 / 3)
    assert result["inclusive_precision"] == pytest.approx(2 / 3)
    assert result["ndcg"] < 1.0


def test_evaluate_query_reports_unjudged_results():
    query = make_query()
    retriever = FakeRetriever(make_results(["D", "A", "B"]))

    result = evaluate_query(retriever, query)

    assert result["actual_grades"] == [
        "unjudged", "relevant", "partial"
    ]
    assert result["unjudged"] == ["D"]
    assert result["judged_count"] == 2
    assert result["coverage"] == pytest.approx(2 / 3)
    assert result["strict_precision"] == pytest.approx(1 / 2)
    assert result["inclusive_precision"] == pytest.approx(1.0)


def test_evaluate_query_rejects_duplicate_judgment_ids():
    query = make_query([
        ["A", "relevant"],
        ["A", "partial"],
    ])
    retriever = FakeRetriever(make_results(["A"]))

    with pytest.raises(ValueError, match="duplicate IDs"):
        evaluate_query(retriever, query)


def test_evaluate_query_rejects_invalid_grade():
    query = make_query([
        ["A", "excellent"],
    ])
    retriever = FakeRetriever(make_results(["A"]))

    with pytest.raises(ValueError, match="invalid benchmark grades"):
        evaluate_query(retriever, query)




def test_evaluate_query_handles_three_results():
    query = make_query(returned_count=3)
    retriever = FakeRetriever(make_results(["A", "B", "C"]))

    result = evaluate_query(retriever, query)

    assert result["denominator"] == 3
    assert len(result["results"]) == 3
