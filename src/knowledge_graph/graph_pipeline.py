import json
from collections import defaultdict

from .graph_builder import KnowledgeGraphBuilder


class KnowledgeGraphPipeline:

    def __init__(self):
        self.builder = KnowledgeGraphBuilder()

    def _reset_builder(self):
        self.builder = KnowledgeGraphBuilder()

    def _add_document(self, record, record_id):
        self.builder.graph.add_node(
            record_id,
            label="DOCUMENT",
            source="historical_record",
            title=record.get("title"),
            source_name=record.get("source_name"),
            source_url=record.get("source_url"),
            source_type=record.get("source_type"),
            repository=record.get("repository"),
            date=record.get("date"),
            place=record.get("place"),
            original_file=record.get("original_file")
        )

    def _add_entity_occurrences(self, record_id, entities, conflicting_labels):
        for entity in entities:
            entity_name = entity.get("text")

            if not entity_name:
                continue

            label = entity.get("label", "UNKNOWN")
            entity_id = entity_name

            if entity_name in conflicting_labels:
                entity_id = f"{entity_name}::{label}"

            actual_entity_id = self.builder.add_entity(
                entity,
                entity_id=entity_id
            )

            self.builder.add_relationship(
                actual_entity_id,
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

    def build_from_file(self, file_path):
        self._reset_builder()

        with open(file_path, "r", encoding="utf-8") as file:
            records = json.load(file)

        labels_by_text = {}

        for record in records:
            for entity in record.get("entities", []):
                entity_name = entity.get("text")

                if entity_name:
                    labels_by_text.setdefault(entity_name, set()).add(
                        entity.get("label", "UNKNOWN")
                    )

        conflicting_labels = {
            name
            for name, labels in labels_by_text.items()
            if len(labels) > 1
        }

        for record in records:
            record_id = record.get("id") or record.get("record_id")

            if not record_id:
                continue

            self._add_document(record, record_id)

            self._add_entity_occurrences(
                record_id,
                record.get("entities", []),
                conflicting_labels
            )

        return self.builder.get_graph()

    def build_from_files(self, cleaned_records_path, extracted_entities_path):
        self._reset_builder()

        with open(cleaned_records_path, "r", encoding="utf-8") as file:
            cleaned_records = json.load(file)

        with open(extracted_entities_path, "r", encoding="utf-8") as file:
            extracted_records = json.load(file)

        cleaned_by_id = {}
        extracted_by_id = {}

        for record in cleaned_records:
            record_id = record.get("id")

            if not record_id:
                raise ValueError("A cleaned record is missing its id.")

            if record_id in cleaned_by_id:
                raise ValueError(f"Duplicate cleaned record ID: {record_id}")

            cleaned_by_id[record_id] = record

        for record in extracted_records:
            record_id = record.get("record_id")

            if not record_id:
                raise ValueError("An extracted record is missing its record_id.")

            if record_id in extracted_by_id:
                raise ValueError(f"Duplicate extracted record ID: {record_id}")

            extracted_by_id[record_id] = record

        cleaned_ids = set(cleaned_by_id)
        extracted_ids = set(extracted_by_id)

        if cleaned_ids != extracted_ids:
            missing = sorted(cleaned_ids - extracted_ids)
            extra = sorted(extracted_ids - cleaned_ids)

            raise ValueError(
                "Dataset record IDs do not match. "
                f"Missing extraction records: {missing[:10]}; "
                f"Extra extraction records: {extra[:10]}"
            )

        labels_by_text = defaultdict(set)

        for record in extracted_records:
            for entity in record.get("entities", []):
                entity_name = entity.get("text")

                if entity_name:
                    labels_by_text[entity_name].add(
                        entity.get("label", "UNKNOWN")
                    )

        conflicting_labels = {
            name
            for name, labels in labels_by_text.items()
            if len(labels) > 1
        }

        for record_id, cleaned_record in cleaned_by_id.items():
            self._add_document(cleaned_record, record_id)

            extracted_record = extracted_by_id[record_id]

            self._add_entity_occurrences(
                record_id,
                extracted_record.get("entities", []),
                conflicting_labels
            )

        return self.builder.get_graph()
