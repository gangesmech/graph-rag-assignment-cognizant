import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv("env/.env")

driver = GraphDatabase.driver(
    os.getenv("NEO4J_URI"),
    auth=(os.getenv("NEO4J_USERNAME"), os.getenv("NEO4J_PASSWORD"))
)

def insert_graph(data):
    """
    Pulls structured JSON mapping layouts into a pure connected Neo4j knowledge cluster.

    Maps Provenance nodes, core entities logic, direct Relationship bindings, and sequentially limits
    multi-step Process bounds through execution pipelines into the Cypher container engine mathematically.

    Args:
        data (dict): Mapping structures pulled from the Pydantic dump validation (entities, relationships, processes, provenance).

    Returns:
        None (Execution yields raw database side-effects).
    """
    if not data:
        return

    with driver.session(database=os.getenv("NEO4J_DB", "neo4j")) as session:

        # 1. Capture Optional Provenance (Source Chunk)
        provenance = data.get("provenance")
        if provenance:
            session.run(
                """
                MERGE (c:Chunk {text: $text})
                SET c.page = $page
                """,
                text=provenance["text"],
                page=provenance["page"]
            )

        # 2. Insert Entities and link explicitly to the Provenance Chunk
        for entity in data.get("entities", []):
            session.run(
                """
                MERGE (e:Entity {name: $name})
                SET e.type = $type
                """,
                name=entity["name"],
                type=entity["type"]
            )
            
            if provenance:
                session.run(
                    """
                    MATCH (c:Chunk {text: $text})
                    MATCH (e:Entity {name: $name})
                    MERGE (c)-[:MENTIONS]->(e)
                    """,
                    text=provenance["text"],
                    name=entity["name"]
                )

        # Insert Relationships
        for rel in data.get("relationships", []):
            session.run(
                """
                MATCH (a:Entity {name: $source})
                MATCH (b:Entity {name: $target})
                MERGE (a)-[r:RELATION {type: $rel}]->(b)
                """,
                source=rel["source"],
                target=rel["target"],
                rel=rel["relation"]
            )
            
        # 3. Insert Business Processes and Sequential Steps
        for process in data.get("processes", []):
            session.run(
                """
                MERGE (p:Process {name: $name})
                """,
                name=process["name"]
            )
            
            if provenance:
                session.run(
                    """
                    MATCH (c:Chunk {text: $text})
                    MATCH (p:Process {name: $name})
                    MERGE (c)-[:MENTIONS]->(p)
                    """,
                    text=provenance["text"],
                    name=process["name"]
                )
                
            prev_step_desc = None
            for idx, step_desc in enumerate(process.get("steps", [])):
                # Create the individual Step node
                session.run(
                    """
                    MERGE (s:Step {desc: $desc})
                    """,
                    desc=step_desc
                )
                
                # Link process -> step
                session.run(
                    """
                    MATCH (p:Process {name: $pname})
                    MATCH (s:Step {desc: $desc})
                    MERGE (p)-[:HAS_STEP {order: $order}]->(s)
                    """,
                    pname=process["name"],
                    desc=step_desc,
                    order=idx + 1
                )
                
                # Link previous step to current step (Sequential Traversal)
                if prev_step_desc:
                    session.run(
                        """
                        MATCH (prev:Step {desc: $prev})
                        MATCH (curr:Step {desc: $desc})
                        MERGE (prev)-[:NEXT]->(curr)
                        """,
                        prev=prev_step_desc,
                        desc=step_desc
                    )
                prev_step_desc = step_desc