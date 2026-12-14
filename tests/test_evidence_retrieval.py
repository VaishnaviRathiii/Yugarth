import pytest

from src.evidence_retrieval import EvidenceRetriever


@pytest.fixture
def sample_records():
    return [
        {
            "id": "IN00001",
            "title": "Ashoka Pillar Inscription",
            "text": "This inscription describes the historical activities of Ashoka.",
            "source_name": "Test Archive",
            "source_url": "https://example.org/ashoka",
            "date": "Ancient",
            "place": "Sanchi"
        },
        {
            "id": "IN00002",
            "title": "Gupta Copper Plate",
            "text": "This record describes land grants and royal administration.",
            "source_name": "Test Archive",
            "source_url": "https://example.org/gupta",
            "date": "Gupta period",
            "place": "Nalanda"
        },
        {
            "id": "IN00003",
            "title": "Sanchi Buddhist Inscription",
            "text": "[unclear: dharma] [supplied: Ashoka] donated a monument.",
            "source_name": "Test Archive",
            "source_url": "https://example.org/sanchi",
            "date": "Ancient",
            "place": "Sanchi"
        }
    ]


def test_retriever_indexes_all_valid_records(sample_records):
    retriever = EvidenceRetriever(sample_records)

    assert len(retriever.records) == 3
    assert retriever.document_matrix.shape[0] == 3


def test_search_returns_relevant_result(sample_records):
    retriever = EvidenceRetriever(sample_records)

    results = retriever.search("Ashoka Pillar", top_k=3)

    assert results
    assert results[0]["id"] == "IN00001"


def test_search_results_are_ranked_by_score(sample_records):
    retriever = EvidenceRetriever(sample_records)

    results = retriever.search("Ashoka", top_k=3)
    scores = [result["score"] for result in results]

    assert scores == sorted(scores, reverse=True)


def test_search_preserves_original_evidence(sample_records):
    retriever = EvidenceRetriever(sample_records)

    results = retriever.search("dharma", top_k=3)

    matching = next(
        result for result in results
        if result["id"] == "IN00003"
    )

    assert "[unclear: dharma]" in matching["evidence"]
    assert "[supplied: Ashoka]" in matching["evidence"]


def test_search_preserves_source_metadata(sample_records):
    retriever = EvidenceRetriever(sample_records)

    results = retriever.search("Ashoka", top_k=3)
    result = next(item for item in results if item["id"] == "IN00001")

    assert result["source_name"] == "Test Archive"
    assert result["source_url"] == "https://example.org/ashoka"
    assert result["place"] == "Sanchi"


def test_unmatched_query_returns_empty_list(sample_records):
    retriever = EvidenceRetriever(sample_records)

    assert retriever.search("quantum spaceship", top_k=5) == []


@pytest.mark.parametrize("query", ["", "   ", None, 123])
def test_invalid_query_is_rejected(sample_records, query):
    retriever = EvidenceRetriever(sample_records)

    with pytest.raises(ValueError):
        retriever.search(query)


@pytest.mark.parametrize("top_k", [0, -1, 1.5, True, "5"])
def test_invalid_top_k_is_rejected(sample_records, top_k):
    retriever = EvidenceRetriever(sample_records)

    with pytest.raises(ValueError):
        retriever.search("Ashoka", top_k=top_k)


def test_empty_records_are_rejected():
    with pytest.raises(ValueError):
        EvidenceRetriever([])


def test_records_without_valid_text_are_rejected():
    records = [
        {"id": "IN00001", "title": "Empty inscription", "text": ""}
    ]

    with pytest.raises(ValueError):
        EvidenceRetriever(records)



def test_search_uses_historical_query_expansion():
    records = [
        {
            "id": "IN_TEST01",
            "title": "Ancient Copper Plate",
            "text": "The king granted gr\u0101ma to a br\u0101hma\u1e47a as agrah\u0101ra.",
            "source_name": "Test Archive"
        }
    ]

    retriever = EvidenceRetriever(records)
    results = retriever.search("land grants", top_k=1)

    assert len(results) == 1
    assert results[0]["id"] == "IN_TEST01"
    assert "gr\u0101ma" in results[0]["evidence"]
