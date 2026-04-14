import pytest
from ingestion.cleaner import clean_text, is_valid_page

def test_clean_text_normalization():
    # Test normalization (NFKD)
    raw = "The cost is 100\u20ac"  # Euro symbol
    cleaned = clean_text(raw)
    assert cleaned == "The cost is 100€"

def test_clean_text_hyphenation():
    # Test broken hyphenation removal
    raw = "Insurance is a knowl-\nedge based industry."
    cleaned = clean_text(raw)
    assert "knowledge" in cleaned
    assert "-\n" not in cleaned

def test_clean_text_noise_removal():
    # Test URL and citation removal
    raw = "Check https://example.com for more details [12]."
    cleaned = clean_text(raw)
    assert "https://" not in cleaned
    assert "[12]" not in cleaned
    assert "Check for more details" in cleaned

def test_clean_text_whitespace():
    # Test whitespace collapse
    raw = "This    has \t too many \n spaces."
    cleaned = clean_text(raw)
    assert cleaned == "This has too many spaces."

def test_is_valid_page():
    # Test short page (invalid)
    assert is_valid_page("Too short", min_chars=50) is False
    
    # Test page with few words (invalid)
    assert is_valid_page("word word word word word", min_words=10) is False
    
    # Test valid page
    valid_text = "This is a valid page with enough characters and words to pass the threshold check."
    assert is_valid_page(valid_text, min_chars=50, min_words=10) is True
