import os
from unstructured.partition.pdf import partition_pdf
from unstructured.documents.elements import NarrativeText, Title, ListItem
from ingestion.cleaner import is_valid_page, clean_text

def extract_pages(pdf_path, output_dir="data/pages", min_chars=50, min_words=10):
    """
    Slices a PDF document into strictly bounded page-by-page chunks using the unstructured library.

    Args:
        pdf_path (str): The relative path to the PDF to extract.
        output_dir (str, optional): The directory where parsed pages are saved. Defaults to "data/pages".
        min_chars (int, optional): Drops pages containing fewer characters. Defaults to 50.
        min_words (int, optional): Drops pages containing fewer words. Defaults to 10.

    Returns:
        list: A tracking array of dicts encapsulating the page layout and semantic text contents.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # Use unstructured to partition, strategy="fast" forces local pdfminer and avoids heavy OCR calls
    elements = partition_pdf(pdf_path, strategy="fast")
    
    pages = []
    current_page_text = []
    current_page_num = 1
    
    for element in elements:
        # Keep only useful semantic text, dropping raw headers/footers
        if isinstance(element, (NarrativeText, Title, ListItem)):
            elem_page_num = element.metadata.page_number
            if elem_page_num is None:
                elem_page_num = current_page_num
                
            # If we've moved to a new page, finalize the current one
            if elem_page_num != current_page_num:
                _finalize_page(current_page_num, current_page_text, pages, output_dir, min_chars, min_words)
                current_page_num = elem_page_num
                current_page_text = []
            
            # Combine element text
            current_page_text.append(str(element))

    # Catch the very last page iteration
    if current_page_text:
        _finalize_page(current_page_num, current_page_text, pages, output_dir, min_chars, min_words)
        
    return pages

def _finalize_page(page_num, text_elements, pages, output_dir, min_chars, min_words):
    """
    A helper function that applies text-cleaner middleware and formally validates 
    and serializes the aggregated elements of a single page boundary.

    Args:
        page_num (int): The current page number index.
        text_elements (list): Stack of raw unstructured elements extracted from the PDF layout on this page.
        pages (list): The reference array compiling all validated pages.
        output_dir (str): The folder destination for local serialization.
        min_chars (int): The noise threshold for characters.
        min_words (int): The noise threshold for words.

    Returns:
        None (Mutates the generic list passed by reference).
    """
    raw_text = "\n".join(text_elements)
    text = clean_text(raw_text)
    
    if is_valid_page(text, min_chars, min_words):
        file_path = os.path.join(output_dir, f"page_{page_num}.txt")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(text)
            
        pages.append({
            "page": page_num,
            "text": text,
            "file": file_path
        })