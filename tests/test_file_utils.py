import os
import pytest
from core.file_utils import load_prompt

def test_load_prompt(tmp_path):
    # Create a temporary prompt file
    d = tmp_path / "prompts"
    d.mkdir()
    p = d / "test_prompt.txt"
    content = "This is a test prompt context."
    p.write_text(content, encoding="utf-8")
    
    # Test loading
    loaded = load_prompt(str(p))
    assert loaded == content

def test_load_prompt_missing_file():
    with pytest.raises(FileNotFoundError):
        load_prompt("non_existent_file.txt")
