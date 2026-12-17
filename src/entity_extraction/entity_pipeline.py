import json
from pathlib import Path

from src.entity_extraction.extractor import HistoricalEntityExtractor


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "cleaned_siddham_records_validated.json"
)

OUTPUT_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "extracted_siddham_entities_pranavi.json"
)


def load_processed_data():
    if not INPUT_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {INPUT_PATH}")

    with open(INPUT_PATH, "r", encoding="utf-8") as file:
        records = json.load(file)

    if not isinstance(records, list):
        raise ValueError("Processed dataset must contain a JSON list.")

    return records


def save_extracted_entities(results):
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print(f"Extracted entities saved to: {OUTPUT_PATH}")


def run_entity_pipeline():
    records = load_processed_data()
    extractor = HistoricalEntityExtractor()

    results = []
    skipped = 0

    for record in records:
        if not isinstance(record, dict):
            skipped += 1
            continue

        title = record.get("title")
        text = record.get("text")

        if not isinstance(title, str) or not isinstance(text, str):
            skipped += 1
            continue

        entities = extractor.extract_record_entities(title, text)

        results.append({
            "record_id": record.get("id"),
            "title": title,
            "source_text": text,
            "language": record.get("language"),
            "source_type": record.get("source_type"),
            "source_name": record.get("source_name"),
            "source_url": record.get("source_url"),
            "original_file": record.get("original_file"),
            "entities": entities
        })

    save_extracted_entities(results)

    total_entities = sum(
        len(record["entities"]) for record in results
    )

    print(f"Records in dataset: {len(records)}")
    print(f"Records processed: {len(results)}")
    print(f"Records skipped: {skipped}")
    print(f"Total entities extracted: {total_entities}")


if __name__ == "__main__":
    run_entity_pipeline()
