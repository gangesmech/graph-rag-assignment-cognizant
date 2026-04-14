from langchain_text_splitters import RecursiveCharacterTextSplitter
from extraction.extractor import extract_graph
from persistence.graph_writer import insert_graph
from ingestion.resolver import EntityResolver
from core.config import RESOLVER_THRESHOLD

def chunk_text(text, max_chunk_size, overlap=100, separator=" "):
    """
    Splits continuous text nodes into overlapping operational semantic chunks.

    Args:
        text (str): The long string block representing the narrative text of a page segment.
        max_chunk_size (int): The maximum character load bound for chunk length constraints.
        overlap (int, optional): Overlap in characters to minimize loss of inter-chunk context. Defaults to 100.
        separator (str, optional): The base character utilized to delimit boundaries. Defaults to " ".

    Returns:
        list: Array of string payloads cleanly split based on the bounds.
    """
    if not text:
        return []
        
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=max_chunk_size,
        chunk_overlap=overlap,
        separators=[separator, "\n\n", "\n", "", " "]
    )
    
    return text_splitter.split_text(text)

resolver = EntityResolver(threshold=RESOLVER_THRESHOLD)

def process_chunk(item):
    """
    Serves as the concurrent worker bridging the Langchain extractor and writing the Neo4j payload.

    Args:
        item (dict): Contains {"text": str, "page": int} payload bound from the pipeline iterator.

    Returns:
        bool: True if extraction payload yields valid content and wrote successfully; False otherwise.
    """
    # print(f"Extracting graph entities for Page {item['page']}...")
    graph_data = extract_graph(item["text"])

    if graph_data:
        # Apply thread-safe Entity Deduplication overrides before hitting graph
        if "entities" in graph_data:
            for entity in graph_data["entities"]:
                if isinstance(entity, dict):
                    entity["name"] = resolver.resolve(entity.get("name", ""))
        
        if "relationships" in graph_data:
            for rel in graph_data["relationships"]:
                if isinstance(rel, dict):
                    rel["source"] = resolver.resolve(rel.get("source", ""))
                    rel["target"] = resolver.resolve(rel.get("target", ""))

        # Add tracking metadata payload for provenance
        graph_data["provenance"] = {"text": item["text"], "page": item["page"]}
        insert_graph(graph_data)
        return True
    return False
