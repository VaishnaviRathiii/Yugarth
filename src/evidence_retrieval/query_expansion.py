import re


# Historical vocabulary verified against the current Siddham corpus.
QUERY_EXPANSIONS = {
    "grants": {
        "triggers": {
            "grant", "grants", "charter", "charters",
            "land", "brahmin", "brahmins"
        },
        "terms": (
            "grāma", "brāhmaṇa", "agrahāra", "brahmadeya"
        )
    },
    "buddhist": {
        "triggers": {
            "buddhist", "buddhism", "buddha", "monk",
            "monks", "monastery", "monasteries",
            "sangha", "stupa"
        },
        "terms": (
            "buddha", "bhikṣu", "saṃgha", "pratimā"
        )
    },
    "administration": {
        "triggers": {
            "village", "villages", "administrative",
            "administration", "division", "divisions",
            "district", "districts", "territory",
            "territories", "settlement", "settlements"
        },
        "terms": (
            "grāma", "viṣaya", "rāṣṭra", "draṅga"
        )
    },
    "genealogy": {
        "triggers": {
            "genealogy", "lineage", "ancestor", "ancestors",
            "descendant", "descendants", "dynasty",
            "dynasties", "family", "families"
        },
        "terms": (
            "putra", "pautra", "prapautra", "kula", "anvaya"
        )
    },
    "merchants": {
        "triggers": {
            "merchant", "merchants", "trader", "traders",
            "trade", "trading", "commerce", "commercial"
        },
        "terms": (
            "vāṇijaka", "vaṇig"
        )
    }
}


def expand_query(query):
    """Add corpus-attested historical vocabulary based on query intent."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query cannot be empty.")

    original_query = query.strip()
    query_tokens = set(re.findall(r"[a-z]+", original_query.casefold()))

    expanded_terms = []

    for category in QUERY_EXPANSIONS.values():
        if query_tokens.intersection(category["triggers"]):
            for term in category["terms"]:
                if term not in expanded_terms:
                    expanded_terms.append(term)

    if not expanded_terms:
        return original_query

    return " ".join([original_query, *expanded_terms])
