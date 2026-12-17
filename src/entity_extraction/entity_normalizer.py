
import re
import unicodedata


class EntityNormalizer:

    def normalize(self, entity_text):
        """Normalize Unicode and whitespace without losing diacritics."""

        if not isinstance(entity_text, str):
            raise TypeError("Entity must be a string.")

        # Standardize equivalent Unicode representations.
        text = unicodedata.normalize("NFC", entity_text)

        # Normalize whitespace.
        text = re.sub(r"\s+", " ", text).strip()

        return text

    def normalize_label(self, label):
        """Map supported labels to YUGARTH entity categories."""

        label_mapping = {
            "PERSON": "PERSON",
            "FAC": "ARTIFACT",
            "DATE": "DATE"
        }

        return label_mapping.get(label, "OTHER")

    def canonicalize(self, entity_text, aliases=None):
        """Resolve explicitly defined historical name variants."""

        normalized = self.normalize(entity_text)

        if not aliases:
            return normalized

        alias_lookup = {
            self.normalize(alias).casefold(): self.normalize(canonical)
            for alias, canonical in aliases.items()
        }

        return alias_lookup.get(normalized.casefold(), normalized)
