import json

from src.knowledge_graph import (
    KnowledgeGraphBuilder,
    RelationshipAnalyzer,
    GraphQueries,
    KnowledgeGraphPipeline
)


def test_add_entities():
    builder = KnowledgeGraphBuilder()
    builder.add_entity({"text": "Ashoka", "label": "PERSON"})
    assert "Ashoka" in builder.get_graph()


def test_add_relationship():
    builder = KnowledgeGraphBuilder()
    builder.add_entity({"text": "Ashoka", "label": "PERSON"})
    builder.add_entity({"text": "Mauryan Empire", "label": "ORGANIZATION"})

    builder.add_relationship("Ashoka", "Mauryan Empire", "RULED")

    assert builder.get_graph().has_edge("Ashoka", "Mauryan Empire")


def test_relationship_analyzer():
    builder = KnowledgeGraphBuilder()
    builder.add_entity({"text": "Ashoka"})
    builder.add_entity({"text": "Mauryan Empire"})
    builder.add_relationship("Ashoka", "Mauryan Empire", "RULED")

    analyzer = RelationshipAnalyzer(builder.get_graph())
    assert len(analyzer.find_relationships("Ashoka")) == 1


def test_graph_queries():
    builder = KnowledgeGraphBuilder()
    builder.add_entity({"text": "Ashoka"})
    builder.add_entity({"text": "Sanchi"})
    builder.add_relationship("Ashoka", "Sanchi", "ASSOCIATED_WITH")

    queries = GraphQueries(builder.get_graph())

    assert queries.get_entity_count() == 2
    assert queries.get_relationship_count() == 1


def test_pipeline_uses_siddham_id_schema(tmp_path):
    records = [
        {
            "id": "IN00001",
            "title": "Allahabad Prasasti",
            "source_name": "Siddham",
            "source_url": "https://example.org/inscription",
            "entities": [
                {
                    "text": "Allahabad",
                    "normalized_name": "Allahabad",
                    "label": "SITE",
                    "source": "historical_site_gazetteer",
                    "source_field": "title",
                    "evidence": "Allahabad",
                    "start": 0,
                    "end": 9,
                    "confidence": 0.95
                }
            ]
        }
    ]

    input_file = tmp_path / "records.json"
    input_file.write_text(
        json.dumps(records),
        encoding="utf-8"
    )

    pipeline = KnowledgeGraphPipeline()
    graph = pipeline.build_from_file(input_file)

    assert "IN00001" in graph
    assert "Allahabad" in graph
    assert graph.has_edge("Allahabad", "IN00001")


def test_pipeline_preserves_occurrence_metadata(tmp_path):
    records = [
        {
            "id": "IN00001",
            "title": "Inscription One",
            "entities": [
                {
                    "text": "Ashoka",
                    "normalized_name": "Ashoka",
                    "label": "PERSON",
                    "source": "known_person_title_match",
                    "source_field": "title",
                    "evidence": "Ashoka",
                    "start": 0,
                    "end": 6,
                    "confidence": 0.95
                },
                {
                    "text": "Ashoka",
                    "normalized_name": "Ashoka",
                    "label": "PERSON",
                    "source": "known_person_body_match",
                    "source_field": "text",
                    "evidence": "Ashoka",
                    "start": 25,
                    "end": 31,
                    "confidence": 0.90
                }
            ]
        },
        {
            "id": "IN00002",
            "title": "Inscription Two",
            "entities": [
                {
                    "text": "Ashoka",
                    "normalized_name": "Ashoka",
                    "label": "PERSON",
                    "source": "known_person_body_match",
                    "source_field": "text",
                    "evidence": "Ashoka",
                    "start": 10,
                    "end": 16,
                    "confidence": 0.90
                }
            ]
        }
    ]

    input_file = tmp_path / "records.json"
    input_file.write_text(
        json.dumps(records),
        encoding="utf-8"
    )

    pipeline = KnowledgeGraphPipeline()
    graph = pipeline.build_from_file(input_file)

    occurrences = list(graph.out_edges("Ashoka", data=True))

    assert len(occurrences) == 3

    assert {
        (target, data["source_field"], data["start"], data["end"])
        for _, target, data in occurrences
    } == {
        ("IN00001", "title", 0, 6),
        ("IN00001", "text", 25, 31),
        ("IN00002", "text", 10, 16)
    }

    assert all(data.get("evidence") == "Ashoka"
               for _, _, data in occurrences)

    assert graph.nodes["Ashoka"]["label"] == "PERSON"
