import concurrent.futures
from ingestion.parser import extract_pages
from core.config import DATA_CLEANING_CONFIG, PAGES_TO_INCLUDE, MAX_CHUNK_SIZE, CHUNK_OVERLAP, MAX_WORKERS, SOURCE_PDF_PATH, PAGES_OUTPUT_DIR
from ingestion.chunker import chunk_text, process_chunk

def run_pipeline(pdf_path, max_pages=10):
    """
    Executes the comprehensive Graph RAG data ingestion pipeline.

    Reads a PDF, extracts text contents, generates semantic chunking blocks, 
    and concurrently pushes extracted Ontology and Process entities into Neo4j.

    Args:
        pdf_path (str): The relative path to the source PDF document.
        max_pages (int, optional): Limits the total number of pages parsed to control API spend. Defaults to 10.
        
    Returns:
        None
    """
    pages = extract_pages(
        pdf_path,
        output_dir=PAGES_OUTPUT_DIR,
        min_chars=DATA_CLEANING_CONFIG["min_chars"],
        min_words=DATA_CLEANING_CONFIG["min_words"]
    )
    print(f"Total structured pages: {len(pages)}")

    all_chunk_tasks = []

    for page in pages[:max_pages]:
        chunks = chunk_text(page["text"], max_chunk_size=MAX_CHUNK_SIZE, overlap=CHUNK_OVERLAP)
        for chunk in chunks:
            all_chunk_tasks.append({
                "text": chunk,
                "page": page["page"]
            })

    print(f"Dispatching {len(all_chunk_tasks)} text chunks sequentially to ThreadPoolExecutor (max_workers={MAX_WORKERS})...")

    # Highly concurrent network I/O requests mapped across workers
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        results = list(executor.map(process_chunk, all_chunk_tasks))
        
    successful = sum(1 for r in results if r)
    print(f"\nPipeline Execution Complete! Persisted {successful} out of {len(all_chunk_tasks)} chunks inside Neo4j.")

if __name__ == "__main__":
    run_pipeline(SOURCE_PDF_PATH, max_pages=PAGES_TO_INCLUDE)