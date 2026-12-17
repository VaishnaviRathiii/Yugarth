
import re

from src.entity_extraction.entity_normalizer import EntityNormalizer


class HistoricalEntityExtractor:
    """
    Dictionary- and rule-based extractor for historical inscription records.

    This is a baseline, not a trained Sanskrit NER model. It finds curated
    names and patterns while preserving exact evidence and character offsets.
    """

    def __init__(self):
        self.normalizer = EntityNormalizer()

        # Backward-compatible examples used by the existing tests.
        self.entity_patterns = {
            "PERSON": [
                "Emperor Ashoka",
                "Ashoka",
            ],
            "DYNASTY": [
                "Mauryan Empire",
                "Mauryan dynasty",
            ],
            "SITE": [
                "Sanchi",
            ],
            "ARTIFACT": [
                "Great Stupa at Sanchi",
                "Sanchi Stupa",
                "Ashoka Pillar",
                "Ashokan inscriptions",
            ],
            "EVENT": [
                "Kalinga War",
                "construction of Sanchi Stupa",
            ],
            "RELIGION": [
                "Buddhism",
                "Buddhist",
            ],
        }

        # Gazetteer of place names observed in the current corpus.
        # This list is corpus-specific and should be reviewed as data expands.
        self.historical_sites = [
            "Tagare",
            "Mandhal",
            "Allahabad",
            "Eran",
            "Nalanda",
            "Gaya",
            "Vidisha",
            "Mathura",
            "Udayagiri",
            "Gadhwa",
            "Sanchi",
            "Mehrauli",
            "Basarh",
            "Mandsaur",
            "Bilsad",
            "Tumain",
            "Damodarpur",
            "Junagadh",
            "Bhitari",
            "Sarnath",
            "Varanasi",
            "Gwalior",
            "Kura",
            "Sanjeli",
            "Gardez",
            "Bijayagadh",
            "Kosam",
            "Tusam",
            "Bodhgaya",
            "Lahore",
            "Susuniya",
            "Faridpur",
            "Ajanta",
            "Pune",
            "Jamb",
            "Belora",
            "Indore",
            "Balaghat",
            "Washim",
            "Yavatmal",
            "Ramtek",
            "Nachna",
            "Ganj",
            "Halsi",
            "Sirsi",
            "Kāsipura",
            "Kesaribedā",
            "Poḍāgaḍh",
            "Pasupati",
            "Deopatan",
            "Lagan Tole",
            "Beṇṇūr",
            "Honnāvar",
            "Nilambur",
        ]

        self.inscription_type_patterns = [
            "Seal Legend",
            "Seal Inscription",
            "Pillar Inscription",
            "Stone Inscription",
            "Cave Inscription",
            "Image Inscription",
            "Rock Inscription",
            "Yūpa Inscription",
            "Praśasti",
            "Graffiti",
            "Graffito",
            "Inscription",
            "Charter",
            "Grant",
            "Donation",
            "Foundation",
            "Stela",
        ]

        # These are physical-object terms in this dataset. Some are broad
        # (for example, "Cave" and "Plate"), so review their context in output.
        self.artifact_patterns = [
            "Copper Scroll",
            "Iron Pillar",
            "Footprint",
            "Liṅga",
            "Pedestal",
            "Pilaster",
            "Relief",
            "Stela",
            "Yūpa",
            "Pillar",
            "Cave",
            "Seal",
            "Image",
            "Base",
            "Plate",
            "Scroll",
        ]

        self.dynasty_patterns = [
            "Vākāṭaka",
            "Yaudheya",
            "Gupta dynasty",
            "Mauryan Empire",
            "Mauryan dynasty",
        ]

        # Curated names found in the corpus or retained for compatibility.
        # Add names only after checking the source record.
        self.known_persons = [
            "Kākutsthavarman",
            "Samudragupta",
            "Candragupta II",
            "Candragupta",
            "Rāmagupta",
            "Kumāragupta II",
            "Kumāragupta I",
            "Kumāragupta",
            "Skandagupta",
            "Budhagupta",
            "Mihirakula",
            "Toramāṇa",
            "Varahadeva",
            "Pravarasena II",
            "Prabhāvatīguptā",
            "Pṛthivīṣeṇa II",
            "Harivarman",
            "Devasena",
            "Naravarman",
            "Avantivarman",
            "Viṣṇugupta",
            "Vyāghradeva",
            "Dharmāditya",
            "Dharmaditya",
            "Khiṅgāla",
            "Bhūta",
            "Mahānāman",
            "Candravarman",
            "Sūryavarman",
            "Īśānavarman",
            "Śarvavarman",
            "Rudrasena II",
            "Rudrasena",
            "Somadeva",
            "Balavardhana",
            "Balasiṃha",
            "Hariṣeṇa",
            "Yaśodharman",
            "Arthapati",
            "Skandavarman",
            "Ravivarman",
            "Kṛṣṇavarman II",
            "Kṛṣṇavarman",
            "Bhogivarman",
            "Citrasena",
            "Mṛgeśavarman",
            "Jinendra",
            "Ābhīrī",
        ]

    def _make_entity(
        self,
        text,
        label,
        start,
        end,
        source_field,
        method,
        confidence=0.95,
        original_label=None,
    ):
        """Build a consistent entity dictionary with exact source evidence."""
        original_text = text[start:end]
        normalized = self.normalizer.normalize(original_text)

        return {
            "text": normalized,
            "normalized_name": normalized,
            "original_label": original_label,
            "label": label,
            "source": method,
            "source_field": source_field,
            "evidence": original_text,
            "start": start,
            "end": end,
            "confidence": confidence,
        }

    @staticmethod
    def _phrase_pattern(phrase):
        """Match a phrase without matching it inside a larger word."""
        return (
            r"(?<!\w)"
            + re.escape(phrase)
            + r"(?!\w)"
        )

    def _find_phrases(
        self,
        text,
        phrases,
        label,
        source_field,
        method="historical_dictionary",
        confidence=0.95,
    ):
        """Find exact phrase matches and preserve their original offsets."""
        candidates = []

        # Longer entries are evaluated first (e.g. Candragupta II before
        # Candragupta), although final overlap handling is done separately.
        unique_phrases = sorted(
            set(phrases),
            key=len,
            reverse=True,
        )

        for phrase in unique_phrases:
            pattern = self._phrase_pattern(phrase)

            for match in re.finditer(pattern, text, flags=re.IGNORECASE):
                candidates.append(
                    self._make_entity(
                        text=text,
                        label=label,
                        start=match.start(),
                        end=match.end(),
                        source_field=source_field,
                        method=method,
                        confidence=confidence,
                    )
                )

        return candidates

    def _find_inflected_persons(self, text, source_field):
        """Match a small set of corpus-verified Sanskrit person forms."""

        supported_inflections = {
            "Kumāragupta": ("sya",),
            "Candragupta": ("sya",),
        }

        candidates = []

        for canonical_name, suffixes in supported_inflections.items():
            for suffix in suffixes:
                pattern = (
                    r"(?<!\w)"
                    + re.escape(canonical_name)
                    + re.escape(suffix)
                    + r"(?!\w)"
                )

                for match in re.finditer(
                    pattern, text, flags=re.IGNORECASE
                ):
                    entity = self._make_entity(
                        text=text,
                        label="PERSON",
                        start=match.start(),
                        end=match.end(),
                        source_field=source_field,
                        method="known_person_inflection_match",
                        confidence=0.80,
                    )

                    entity["text"] = canonical_name
                    entity["normalized_name"] = canonical_name
                    candidates.append(entity)

        return candidates

    def _extract_dates(self, text, source_field):
        """Extract supported era, regnal-year and absolute-date expressions."""
        candidates = []

        date_patterns = [
            (
                "ERA_YEAR",
                r"\bGE\s*\d+\b",
            ),
            (
                "REGNAL_YEAR",
                r"\bYear\s+\d+\b",
            ),
            (
                "DATE",
                r"\b\d+(?:st|nd|rd|th)?\s+"
                r"century(?:\s+(?:BCE|CE|BC|AD))?\b",
            ),
            (
                "DATE",
                r"\b\d{1,4}\s*(?:BCE|CE|BC|AD)\b",
            ),
        ]

        for label, pattern in date_patterns:
            for match in re.finditer(pattern, text, flags=re.IGNORECASE):
                candidates.append(
                    self._make_entity(
                        text=text,
                        label=label,
                        start=match.start(),
                        end=match.end(),
                        source_field=source_field,
                        method="date_rule",
                        confidence=0.99,
                    )
                )

        return candidates

    def _extract_title_persons(self, title):
        """
        Find curated ruler/person names in titles.

        Exact matching is intentional: it avoids guessing at unfamiliar
        Sanskrit inflections, but it will miss names joined to suffixes.
        """
        return self._find_phrases(
            title,
            self.known_persons,
            "PERSON",
            "title",
            method="known_person_title_match",
            confidence=0.90,
        )

    def _extract_title_entities(self, title):
        """Extract entities from the title using corpus-backed dictionaries."""
        candidates = []

        candidates.extend(
            self._find_phrases(
                title,
                self.historical_sites,
                "SITE",
                "title",
                method="historical_site_gazetteer",
                confidence=0.95,
            )
        )

        # Treat numbered caves as a single artifact mention, e.g. Cave 16.
        # The generic "Cave" match is removed for the same label by
        # _remove_duplicate_matches because it is contained in "Cave 16".
        for match in re.finditer(
            r"\bCave\s+\d+\b",
            title,
            flags=re.IGNORECASE,
        ):
            candidates.append(
                self._make_entity(
                    title,
                    "ARTIFACT",
                    match.start(),
                    match.end(),
                    "title",
                    "numbered_cave_rule",
                    confidence=0.95,
                )
            )

        candidates.extend(
            self._find_phrases(
                title,
                self.inscription_type_patterns,
                "INSCRIPTION_TYPE",
                "title",
                method="inscription_type_dictionary",
                confidence=0.95,
            )
        )

        candidates.extend(
            self._find_phrases(
                title,
                self.artifact_patterns,
                "ARTIFACT",
                "title",
                method="artifact_dictionary",
                confidence=0.90,
            )
        )

        candidates.extend(
            self._find_phrases(
                title,
                self.dynasty_patterns,
                "DYNASTY",
                "title",
                method="dynasty_dictionary",
                confidence=0.95,
            )
        )

        candidates.extend(self._extract_title_persons(title))
        candidates.extend(self._extract_dates(title, "title"))

        return candidates

    def _extract_body_entities(self, text):
        """Extract dictionary-supported entities and dates from body text."""
        candidates = []

        for label, phrases in self.entity_patterns.items():
            candidates.extend(
                self._find_phrases(
                    text,
                    phrases,
                    label,
                    "text",
                    method="body_dictionary",
                    confidence=0.90,
                )
            )

        # Exact known-person matches. Bhūta is intentionally excluded from
        # body matching because it previously caused false-positive PERSONs.
        candidates.extend(
            self._find_phrases(
                text,
                [
                    person
                    for person in self.known_persons
                    if person.encode("unicode_escape") != b"Bh\u016bta"
                ],
                "PERSON",
                "text",
                method="known_person_body_match",
                confidence=0.85,
            )
        )

        # Match the corpus-verified Sanskrit inflections of selected rulers.
        candidates.extend(
            self._find_inflected_persons(text, "text")
        )

        candidates.extend(self._extract_dates(text, "text"))

        return candidates

    def _remove_duplicate_matches(self, candidates):
        """
        Remove duplicate/contained overlaps of the same label and field.

        Different labels are retained (for example, "Seal Legend" as an
        inscription type and "Seal" as an artifact). Title and body offsets
        are independent, so matches from different fields are never compared.
        """
        candidates = sorted(
            candidates,
            key=lambda item: (
                item["source_field"],
                item["start"],
                -(item["end"] - item["start"]),
                item["label"],
            ),
        )

        selected = []

        for candidate in candidates:
            duplicate = False

            for existing in selected:
                if candidate["source_field"] != existing["source_field"]:
                    continue

                if candidate["label"] != existing["label"]:
                    continue

                overlaps = (
                    candidate["start"] < existing["end"]
                    and candidate["end"] > existing["start"]
                )

                if overlaps:
                    duplicate = True
                    break

            if not duplicate:
                selected.append(candidate)

        return sorted(
            selected,
            key=lambda item: (
                0 if item["source_field"] == "title" else 1,
                item["start"],
                item["end"],
                item["label"],
            ),
        )

    def extract_entities(self, text):
        """Extract entities from a standalone body-text passage."""
        if not isinstance(text, str):
            raise TypeError("Input must be a string.")

        if not text.strip():
            return []

        return self._remove_duplicate_matches(
            self._extract_body_entities(text)
        )

    def extract_title_entities(self, title):
        """Extract entities specifically from an inscription title."""
        if not isinstance(title, str):
            raise TypeError("Title must be a string.")

        if not title.strip():
            return []

        return self._remove_duplicate_matches(
            self._extract_title_entities(title)
        )

    def extract_record_entities(self, title, text):
        """Extract title and body entities while preserving field provenance."""
        if not isinstance(title, str):
            raise TypeError("Title must be a string.")

        if not isinstance(text, str):
            raise TypeError("Text must be a string.")

        candidates = []
        candidates.extend(self._extract_title_entities(title))
        candidates.extend(self._extract_body_entities(text))

        return self._remove_duplicate_matches(candidates)


if __name__ == "__main__":
    extractor = HistoricalEntityExtractor()

    sample_title = "Mandhal Charter of Pravarasena II, Year 17"
    sample_text = (
        "Emperor Ashoka ruled the Mauryan Empire "
        "and supported Buddhism."
    )

    print("TITLE ENTITIES:")
    for entity in extractor.extract_title_entities(sample_title):
        print(entity)

    print("\nBODY ENTITIES:")
    for entity in extractor.extract_entities(sample_text):
        print(entity)
