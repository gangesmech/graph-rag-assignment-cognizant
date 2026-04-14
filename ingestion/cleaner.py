import re
import unicodedata

def is_valid_page(text, min_chars=50, min_words=10):
    """
    Analyzes text volume to determine if a page holds meaningful logic or is irrelevant noise.

    Args:
        text (str): The concatenated characters derived from elements within a single PDF page boundary.
        min_chars (int, optional): Lowest bound of required distinct string symbols. Defaults to 50.
        min_words (int, optional): Lowest bound of delimited word tokens. Defaults to 10.

    Returns:
        bool: True if sufficient content guarantees value; False otherwise.
    """
    if not text:
        return False

    text = text.strip()

    # Character threshold
    if len(text) < min_chars:
        return False

    # Word threshold
    if len(text.split()) < min_words:
        return False

    return True

def clean_text(text):
    """
    Pre-processes text extracted from PDFs to optimize NLP structure.
    
    Resolves Unicode, broken hyphens, urls, bounding characters, 
    and excessive padding whitespace logic that break standard embeddings.

    Args:
        text (str): The raw string extracted mechanically using unstructured package boundaries.

    Returns:
        str: Transformed normalized payload optimized for prompt insertion logic.
    """
    if not text:
        return text
        
    # 1. Normalize Unicode (fixes weird ligatures and curved quotes)
    text = unicodedata.normalize('NFKD', text)
    
    # 2. Fix broken hyphenated words (e.g., "knowl-\nedge" -> "knowledge")
    text = re.sub(r'(\w+)-\n(\w+)', r'\1\2', text)
    
    # 3. Quick removal of URLs (helpful for reducing graph noise)
    text = re.sub(r'https?://\S+|www\.\S+', '', text)
    
    # 4. Remove citation brackets e.g., [1], [23] (reduces hallucinated 'nodes')
    text = re.sub(r'\[\d+\]', '', text)
    
    # 5. Collapse all remaining whitespace (including \n, \t, etc.) into a single space space
    text = re.sub(r'\s+', ' ', text)
    
    return text.strip()