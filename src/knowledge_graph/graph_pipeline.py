import json

from .graph_builder import KnowledgeGraphBuilder


class KnowledgeGraphPipeline:

    def __init__(self):
        self.builder = KnowledgeGraphBuilder()

    def build_from_file(self, file_path):
        with open(file_path, "r", encoding="utf-8") as file:
            records = json.load(file)

        for record in records:
            record_id = record.get("id") or record.get("record_id")

            if not record_id:
                continue

            self.builder.graph.add_node(
                record_id,
                label="DOCUMENT",
                source="historical_record",
                title=record.get("title"),
                source_name=record.get("source_name"),
                source_url=record.get("source_url")
            )

            for entity in record.get("entities", []):
                entity_name = entity.get("text")

                if not entity_name:
                    continue

                self.builder.add_entity(entity)

                self.builder.add_relationship(
                    entity_name,
                    record_id,
                    "APPEARS_IN",
                    evidence=entity.get("evidence"),
                    extraction_source=entity.get("source"),
                    source_field=entity.get("source_field"),
                    start=entity.get("start"),
                    end=entity.get("end"),
                    confidence=entity.get("confidence"),
                    normalized_name=entity.get("normalized_name")
                )

        return self.builder.get_graph()
