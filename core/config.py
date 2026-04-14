"""
Global Configuration for the Graph RAG Pipeline
"""
import json
import os
import sys

# Scan system arguments for a custom --config or -c flag before defaulting to root JSON
custom_config_path = None
for i, arg in enumerate(sys.argv):
    if arg in ('--config', '-c') and i + 1 < len(sys.argv):
        custom_config_path = sys.argv[i + 1]
        break

if custom_config_path:
    config_path = custom_config_path
else:
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.json')

with open(config_path, 'r', encoding='utf-8') as f:
    _config = json.load(f)

# Group: data_cleaning
DATA_CLEANING_CONFIG = _config.get("data_cleaning", {
    "min_chars": 50,
    "min_words": 10
})

# Group: pipeline
_pipeline = _config.get("pipeline", {})

# Global system flag to enable verbose logging output across the architecture.
DEBUG_MODE = _pipeline.get("debug_mode", False)

# The relative path pointing to the unstructured document mapping origin.
_source_pdf_override = None

# Local ephemeral folder to write parsed PDF segments before semantic chunking.
PAGES_OUTPUT_DIR = _pipeline.get("pages_output_dir", "data/pages")

# The absolute maximum number of pages sequentially extracted from the root PDF document.
PAGES_TO_INCLUDE = _pipeline.get("pages_to_include", 50)

# The thread pool boundary. Dictates how many HTTP requests to OpenAI to execute concurrently.
MAX_WORKERS = _pipeline.get("max_workers", 8)

# Group: chunking
_chunking = _config.get("chunking", {})

# Langchain RecursiveTextSplitter boundary limit. Controls maximum characters permitted.
MAX_CHUNK_SIZE = _chunking.get("max_chunk_size", 1000)

# Character overlap between adjacent chunks. Repetitive overlap prevents orphans.
CHUNK_OVERLAP = _chunking.get("chunk_overlap", 100)

# Group: knowledge_graph
_kg = _config.get("knowledge_graph", {})

# RapidFuzz string permuting threshold for merging Entity graph nodes.
RESOLVER_THRESHOLD = _kg.get("resolver_threshold", 85.0)

# Group: llm
_llm = _config.get("llm", {})

# The Generative AI LLM utilized for entity extraction and Cypher translation.
LLM_MODEL = _llm.get("model", "gpt-4o-mini")

# Deterministic threshold for the Language Model. Zero equals strict analytical mode.
LLM_TEMPERATURE = _llm.get("temperature", 0.0)

# Group: prompts
_prompts = _config.get("prompts", {})

# Scan system arguments for optional, independent prompt path overrides
_cypher_prompt_override = None
_extraction_prompt_override = None
for i, arg in enumerate(sys.argv):
    if arg == '--cypher-prompt' and i + 1 < len(sys.argv):
        _cypher_prompt_override = sys.argv[i + 1]
    elif arg == '--extraction-prompt' and i + 1 < len(sys.argv):
        _extraction_prompt_override = sys.argv[i + 1]
    elif arg in ('--data-path', '-d') and i + 1 < len(sys.argv):
        _source_pdf_override = sys.argv[i + 1]

# Relative path to the Cypher generation prompt consumed by the query engine retrieval chain.
CYPHER_PROMPT_PATH = _cypher_prompt_override or _prompts.get(
    "cypher_generation", "prompts/cypher_generation.txt"
)

# Relative path to the unified entity extraction prompt consumed during ingestion.
EXTRACTION_PROMPT_PATH = _extraction_prompt_override or _prompts.get(
    "unified_extraction", "prompts/unified_extraction.txt"
)

# Move source PDF path evaluation to the end to support overrides
SOURCE_PDF_PATH = _source_pdf_override or _pipeline.get(
    "source_pdf_path", "data/commercial_property_insurance.pdf"
)