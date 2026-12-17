import unittest

from src.entity_extraction.extractor import HistoricalEntityExtractor


class TestEntityExtractionRegressions(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.extractor = HistoricalEntityExtractor()

    def test_bhuta_is_not_extracted_as_body_person(self):
        entities = self.extractor.extract_entities("Bhūta")
        self.assertFalse(
            any(e["text"] == "Bhūta" and e["label"] == "PERSON" for e in entities)
        )

    def test_bhuta_remains_available_in_title_matching(self):
        entities = self.extractor.extract_title_entities("Bhūta")
        self.assertTrue(
            any(e["text"] == "Bhūta" and e["label"] == "PERSON" for e in entities)
        )

    def test_known_sanskrit_person_inflections(self):
        text = "kumāraguptasya candraguptasya"
        entities = self.extractor.extract_entities(text)

        persons = [
            e for e in entities
            if e["label"] == "PERSON"
            and e["source"] == "known_person_inflection_match"
        ]

        self.assertEqual(
            {e["text"] for e in persons},
            {"Kumāragupta", "Candragupta"}
        )

        for entity in persons:
            self.assertEqual(
                text[entity["start"]:entity["end"]],
                entity["evidence"]
            )


if __name__ == "__main__":
    unittest.main()
