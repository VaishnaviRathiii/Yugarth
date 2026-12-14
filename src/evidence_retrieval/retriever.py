import json
import re
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .query_expansion import expand_query


class EvidenceRetriever:
    """
    Local TF-IDF retrieval engine for historical inscription records.

    Titles are repeated to give them additional weight during indexing.
    Original inscription text is preserved in returned results.
    """

    def __init__(self, records):
        if not isinstance(records, list) or not records:
            raise ValueError("Records must be a non-empty list.")

        self.records = []
        self.documents = []

        for record in records:
            if not isinstance(record, dict):
                continue

            text = record.get("text", "")
            if not isinstance(text, str) or not text.strip():
                continue

            title = str(record.get("title") or "")

            self.records.append(record)

            # Give title terms additional weight without changing source data.
            searchable_text = f"{title} {title} {text}"
            self.documents.append(searchable_text)

        if not self.documents:
            raise ValueError("No valid inscription documents found.")

        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            sublinear_tf=True,
            stop_words="english",
            token_pattern=r"(?u)\b\w+\b"
        )

        self.document_matrix = self.vectorizer.fit_transform(
            self.documents
        )

    @classmethod
    def from_json(cls, file_path):
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"Dataset not found: {path}")

        with path.open("r", encoding="utf-8") as file:
            records = json.load(file)

        return cls(records)

    def search(self, query, top_k=5):
        """
        Return the top matching inscriptions for a search query.
        Results with zero similarity are excluded.
        """

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Search query cannot be empty.")

        if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k < 1:
            raise ValueError("top_k must be a positive integer.")

        expanded_query = expand_query(query)
        query_vector = self.vectorizer.transform([expanded_query])

        scores = cosine_similarity(
            query_vector,
            self.document_matrix
        ).flatten()

        ranked_indices = scores.argsort()[::-1]

        results = []

        for index in ranked_indices:
            score = float(scores[index])

            if score <= 0:
                break

            record = self.records[index]

            results.append({
                "id": record.get("id"),
                "title": record.get("title"),
                "score": round(score, 4),
                "evidence": record.get("text"),
                "source_name": record.get("source_name"),
                "source_url": record.get("source_url"),
                "date": record.get("date"),
                "place": record.get("place")
            })

            if len(results) >= top_k:
                break

        return results
