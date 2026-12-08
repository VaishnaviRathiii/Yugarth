import json
from collections import Counter
from pathlib import Path

from src.entity_extraction.extractor import HistoricalEntityExtractor


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_PATH = PROJECT_ROOT / "data" / "processed" / "cleaned_siddham_records.json"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "extracted_siddham_entities.json"


def load_processed_data(input_path=INPUT_PATH):
    if not input_path.exists():
        raise FileNotFoundError(f"Dataset not found: {input_path}")

    with input_path.open("r", encoding="utf-8") as file:
        records = json.load(file)

    if not isinstance(records, list):
        raise ValueError("Dataset must contain a JSON list.")

    return records


def save_extracted_entities(results, output_path=OUTPUT_PATH):
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(results, file, ensure_ascii=False, indent=2)


def process_records(records, limit=None):
    extractor = HistoricalEntityExtractor()
    selected_records = records if limit is None else records[:limit]

    results = []

    for index, record in enumerate(selected_records, start=1):
        if not isinstance(record, dict):
            raise ValueError(f"Record {index} is not a dictionary.")

        record_id = record.get("id")
        title = record.get("title")
        text = record.get("text")

        if not record_id:
            raise ValueError(f"Record {index} has no ID.")

        if not isinstance(title, str):
            raise ValueError(f"Invalid title in record {record_id}.")

        if not isinstance(text, str):
            raise ValueError(f"Invalid text in record {record_id}.")

        entities = extractor.extract_record_entities(title, text)

        enriched_record = dict(record)
        enriched_record["entities"] = entities

        results.append(enriched_record)

    return results


def run_entity_pipeline(limit=None, output_path=OUTPUT_PATH):
    records = load_processed_data()
    results = process_records(records, limit=limit)

    save_extracted_entities(results, output_path)

    total_entities = sum(len(record["entities"]) for record in results)
    label_counts = Counter(
        entity["label"]
        for record in results
        for entity in record["entities"]
    )

    print("\nENTITY EXTRACTION SUMMARY")
    print("-------------------------")
    print("Records processed:", len(results))
    print("Total entities extracted:", total_entities)
    print("Records without entities:", sum(
        1 for record in results if not record["entities"]
    ))
    print("\nEntity counts by label:")

    for label, count in sorted(label_counts.items()):
        print(f"{label}: {count}")

    print("\nOutput saved to:", output_path)


if __name__ == "__main__":
    run_entity_pipeline()
