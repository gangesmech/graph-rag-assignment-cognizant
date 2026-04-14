import pytest
from ingestion.resolver import EntityResolver

def test_exact_match():
    resolver = EntityResolver(threshold=85.0)
    name1 = resolver.resolve("Commercial Property")
    name2 = resolver.resolve("commercial property ") # normalized to lower and trimmed in logic
    assert name1 == "Commercial Property"
    assert name2 == "Commercial Property"

def test_fuzzy_match_high_similarity():
    # RapidFuzz should merge these if threshold is met
    resolver = EntityResolver(threshold=80.0)
    name1 = resolver.resolve("Insurance Policy")
    name2 = resolver.resolve("Insurance Polcy") # typo
    assert name1 == "Insurance Policy"
    assert name2 == "Insurance Policy"

def test_fuzzy_match_low_similarity():
    # Should stay as separate entities
    resolver = EntityResolver(threshold=95.0)
    name1 = resolver.resolve("Policy A")
    name2 = resolver.resolve("Policy B")
    assert name1 == "Policy A"
    assert name2 == "Policy B"

def test_resolver_empty_input():
    resolver = EntityResolver()
    assert resolver.resolve("") == ""
    assert resolver.resolve(None) is None
