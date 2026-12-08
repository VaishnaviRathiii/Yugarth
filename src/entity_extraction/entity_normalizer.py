import re
import unicodedata


class EntityNormalizer:

    def normalize(self, entity_text):
        """Normalize Unicode and whitespace without losing diacritics."""

        if not isinstance(entity_text, str):
            raise TypeError("Entity must be a string.")

        # Standardize equivalent Unicode representations.
        text = unicodedata.normalize("NFC", entity_text)

        # Normalize repeated whitespace.
        return re.sub(r"\s+", " ", text).strip()

    def normalize_label(self, label):
        """Map reliable generic spaCy labels to YUGARTH categories."""

        label_mapping = {
            "PERSON": "PERSON",
            "FAC": "ARTIFACT",
            "DATE": "DATE"
        }

        return label_mapping.get(label, "OTHER")