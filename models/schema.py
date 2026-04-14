from pydantic import BaseModel, Field
from typing import List

class Entity(BaseModel):
    """Represents a discrete, normalized concept or object fundamental to the insurance ontology."""
    name: str = Field(description="Normalized name of the entity, e.g., 'Policy' or 'Property'")
    type: str = Field(description="The category of the entity, e.g., 'Policy', 'Coverage', 'Risk'")

class Relationship(BaseModel):
    """Maps the semantic, directional interaction between two distinct entities within the graph."""
    source: str = Field(description="Name of the source entity")
    relation: str = Field(description="The relationship action, e.g., 'covers', 'impacts', 'includes'")
    target: str = Field(description="Name of the target entity")

class Process(BaseModel):
    """Defines an overarching business workflow alongside its exact sequential steps."""
    name: str = Field(description="Name of the overarching business process, e.g., 'Claim Filing'")
    steps: List[str] = Field(description="Strict sequential array of process step descriptions")

class GraphData(BaseModel):
    """The root payload schema enforcing the LLM structured extraction output, holding all entities, relationships, and processes."""
    entities: List[Entity] = Field(description="A list of conceptual entities extracted from the text")
    relationships: List[Relationship] = Field(description="A list of semantic relationships mapping the extracted entities")
    processes: List[Process] = Field(default_factory=list, description="A list of multi-step business processes")
