import pytest

from src.evidence_retrieval.query_expansion import expand_query


def test_grant_query_adds_historical_vocabulary():
    result = expand_query("land grants and donations")
    assert "grāma" in result
    assert "brāhmaṇa" in result
    assert "agrahāra" in result
    assert "brahmadeya" in result


def test_buddhist_query_adds_historical_vocabulary():
    result = expand_query("Buddhist religious establishments")
    assert "buddha" in result
    assert "bhikṣu" in result
    assert "saṃgha" in result


def test_administration_query_adds_historical_vocabulary():
    result = expand_query("villages and administrative divisions")
    assert "grāma" in result
    assert "viṣaya" in result
    assert "rāṣṭra" in result
    assert "draṅga" in result


def test_genealogy_query_adds_historical_vocabulary():
    result = expand_query("royal family lineage")
    assert "putra" in result
    assert "pautra" in result
    assert "prapautra" in result
    assert "kula" in result
    assert "anvaya" in result


def test_merchant_query_adds_historical_vocabulary():
    result = expand_query("merchants and trade")
    assert "vāṇijaka" in result
    assert "vaṇig" in result


def test_unrelated_query_remains_unchanged():
    query = "quantum spaceship"
    assert expand_query(query) == query


def test_original_query_is_preserved():
    query = "Land grants made by kings"
    result = expand_query(query)
    assert result.startswith(query)


@pytest.mark.parametrize("query", ["", "   ", None, 123])
def test_invalid_query_is_rejected(query):
    with pytest.raises(ValueError):
        expand_query(query)


def test_merchant_donation_query_does_not_add_grant_vocabulary():
    result = expand_query("donations made by merchants and individuals")
    assert "v\u0101\u1e47ijaka" in result
    assert "va\u1e47ig" in result
    assert "gr?ma" not in result
    assert "br?hma?a" not in result


def test_jaina_image_query_does_not_add_buddhist_vocabulary():
    query = "Jaina images and religious donations"
    assert expand_query(query) == query
