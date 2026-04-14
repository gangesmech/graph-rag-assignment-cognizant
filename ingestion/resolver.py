import threading
from rapidfuzz import fuzz, process

class EntityResolver:
    """
    Thread-safe deduplication engine to consolidate mathematically similar extraction variants.
    Prevents Graph fragments by merging ('Property', 'property ', 'Property Inc')
    """
    def __init__(self, threshold=85.0):
        """
        Initializes the EntityResolver with a specified acceptable fuzzy match threshold.
        """
        self.known_entities = {}
        self.threshold = threshold
        self.lock = threading.Lock()
        
    def resolve(self, entity_name: str) -> str:
        """
        Evaluates an entity name against a cached state of known entities.
        Returns the original root name if a fuzzy match (levenshtein distance) is successful.
        """
        if not entity_name:
            return entity_name
            
        query = entity_name.strip()
        query_key = query.lower()
        
        # Block multi-threading overrides securely
        with self.lock:
            # 1. Exact case-insensitive cache match
            if query_key in self.known_entities:
                return self.known_entities[query_key]
                
            # 2. Extract best Fuzzy Levenshtein Match against cached variants
            if self.known_entities:
                choices = list(self.known_entities.values())
                best_match = process.extractOne(query, choices, scorer=fuzz.ratio)
                
                # If similarity exceeds our parameter limit, squash the graph node
                if best_match and best_match[1] >= self.threshold:
                    matched_name = best_match[0]
                    self.known_entities[query_key] = matched_name
                    return matched_name
                    
            # 3. Completely unrecognized, create a new master entity record
            self.known_entities[query_key] = query
            return query
