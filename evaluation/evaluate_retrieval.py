import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.evidence_retrieval import EvidenceRetriever
DATASET_PATH = ROOT / "data" / "processed" / "siddham_records.json"
BENCHMARK_PATH = ROOT / "evaluation" / "evidence_retrieval_qrels.json"

TOP_K = 5

GAINS = {
    "relevant": 2,
    "partial": 1,
    "irrelevant": 0
}


def load_json(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def calculate_dcg(grades):
    return sum(
        GAINS[grade] / math.log2(rank + 1)
        for rank, grade in enumerate(grades, start=1)
    )


def evaluate_query(retriever, query_data):
    query = query_data["query"]
    judgments = query_data["judgments"]
    query_id = query_data["query_id"]

    if not judgments:
        raise ValueError(f"{query_id}: benchmark has no relevance judgments.")

    judgment_ids = [record_id for record_id, _ in judgments]

    if len(judgment_ids) != len(set(judgment_ids)):
        raise ValueError(
            f"{query_id}: duplicate IDs in benchmark judgments."
        )

    invalid_grades = [
        grade for _, grade in judgments
        if grade not in GAINS
    ]
    if invalid_grades:
        raise ValueError(
            f"{query_id}: invalid benchmark grades: {invalid_grades}"
        )

    relevance = dict(judgments)
    results = retriever.search(query, top_k=TOP_K)
    result_ids = [result["id"] for result in results]

    if len(result_ids) != len(set(result_ids)):
        raise ValueError(f"{query_id}: duplicate result IDs found.")

    unjudged = [
        record_id for record_id in result_ids
        if record_id not in relevance
    ]

    actual_grades = [
        relevance.get(record_id, "unjudged")
        for record_id in result_ids
    ]

    judged_positions = [
        (rank, relevance[record_id])
        for rank, record_id in enumerate(result_ids, start=1)
        if record_id in relevance
    ]

    judged_count = len(judged_positions)

    strict_hits = sum(
        grade == "relevant"
        for _, grade in judged_positions
    )
    inclusive_hits = sum(
        grade in ("relevant", "partial")
        for _, grade in judged_positions
    )

    # Precision is calculated over judged results only.
    # Judgment coverage must always be reported alongside it.
    strict_precision = (
        strict_hits / judged_count if judged_count else 0.0
    )
    inclusive_precision = (
        inclusive_hits / judged_count if judged_count else 0.0
    )

    # Evaluate the relative order of judged results only.
    # Unjudged records are excluded, not treated as irrelevant.
    judged_grades = [
        grade for _, grade in judged_positions
    ]
    actual_dcg = calculate_dcg(judged_grades[:TOP_K])

    ideal_grades = sorted(
        [grade for _, grade in judgments],
        key=lambda grade: GAINS[grade],
        reverse=True
    )
    ideal_dcg = calculate_dcg(ideal_grades[:TOP_K])
    ndcg = actual_dcg / ideal_dcg if ideal_dcg else 0.0

    coverage = (
        judged_count / len(results) if results else 0.0
    )

    return {
        "query_id": query_id,
        "query": query,
        "results": results,
        "actual_grades": actual_grades,
        "strict_hits": strict_hits,
        "inclusive_hits": inclusive_hits,
        "denominator": judged_count,
        "judged_count": judged_count,
        "coverage": coverage,
        "strict_precision": strict_precision,
        "inclusive_precision": inclusive_precision,
        "ndcg": ndcg,
        "unjudged": unjudged
    }


def main():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(DATASET_PATH)

    if not BENCHMARK_PATH.exists():
        raise FileNotFoundError(BENCHMARK_PATH)

    records = load_json(DATASET_PATH)
    benchmark = load_json(BENCHMARK_PATH)

    expected_record_count = benchmark["record_count"]
    if len(records) != expected_record_count:
        raise ValueError(
            f"Dataset count mismatch: benchmark expects "
            f"{expected_record_count}, but dataset contains {len(records)}."
        )

    benchmark_cutoff = benchmark["metric_policy"]["ndcg_cutoff"]
    if TOP_K != benchmark_cutoff:
        raise ValueError(
            f"TOP_K ({TOP_K}) does not match benchmark "
            f"nDCG cutoff ({benchmark_cutoff})."
        )

    if not benchmark["queries"]:
        raise ValueError("Benchmark contains no queries.")

    print("=" * 80)
    print("YUGARTH — AUTOMATED EVIDENCE RETRIEVAL EVALUATION")
    print("=" * 80)

    print("Dataset records:", len(records))
    print("Benchmark version:", benchmark["version"])
    print("Benchmark queries:", len(benchmark["queries"]))
    print("Top K:", TOP_K)

    retriever = EvidenceRetriever(records)

    evaluations = []

    for query_data in benchmark["queries"]:
        result = evaluate_query(retriever, query_data)
        evaluations.append(result)

        print("\n" + "-" * 80)
        print(f"{result['query_id']}: {result['query']}")

        for rank, item in enumerate(result["results"], start=1):
            grade = result["actual_grades"][rank - 1]

            print(
                f"  {rank}. {item['id']} | "
                f"{grade} | score={item['score']:.4f}"
            )

        print(
            f"  Strict precision: "
            f"{result['strict_precision']:.4f}"
        )
        print(
            f"  Inclusive precision: "
            f"{result['inclusive_precision']:.4f}"
        )
        print(
            f"  Judgment coverage: {result['judged_count']}/"
            f"{len(result['results'])} "
            f"({result['coverage']:.2%})"
        )
        if result["unjudged"]:
            print(f"  Unjudged IDs: {result['unjudged']}")
        print(f"  nDCG@{TOP_K}: {result['ndcg']:.4f}")

    macro_strict = sum(
        item["strict_precision"] for item in evaluations
    ) / len(evaluations)

    macro_inclusive = sum(
        item["inclusive_precision"] for item in evaluations
    ) / len(evaluations)

    macro_ndcg = sum(
        item["ndcg"] for item in evaluations
    ) / len(evaluations)

    total_hits = sum(item["strict_hits"] for item in evaluations)
    total_inclusive = sum(
        item["inclusive_hits"] for item in evaluations
    )
    total_results = sum(
        item["denominator"] for item in evaluations
    )

    micro_strict = (
        total_hits / total_results if total_results else 0.0
    )

    micro_inclusive = (
        total_inclusive / total_results if total_results else 0.0
    )

    print("\n" + "=" * 80)
    print("FINAL EVALUATION")
    print("=" * 80)

    print(f"Macro strict precision:    {macro_strict:.4f}")
    print(f"Macro inclusive precision: {macro_inclusive:.4f}")
    print(f"Micro strict precision:    {micro_strict:.4f}")
    print(f"Micro inclusive precision: {micro_inclusive:.4f}")
    print(f"Macro nDCG@{TOP_K}:              {macro_ndcg:.4f}")

    total_judged = sum(
        item["judged_count"] for item in evaluations
    )
    total_retrieved = sum(
        len(item["results"]) for item in evaluations
    )
    overall_coverage = (
        total_judged / total_retrieved if total_retrieved else 0.0
    )
    print(f"Overall judgment coverage:       {overall_coverage:.4f}")

    print("\nEVALUATION COMPLETED")


if __name__ == "__main__":
    main()
