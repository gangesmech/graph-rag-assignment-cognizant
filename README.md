# Graph RAG AI Assistant

**Assignment Overview:**
> *"Attached is a process document of Commercial Property insurance. You have to create a GRAPH RAG based chat bot for this. It should also be able to create meaningful Ontology, and process flows from this document. Note: Do not ingest the document as a whole. You can consume page by page or set of pages at once while creating the graph."*

To satisfy these requirements, this project provides a configurable incremental ingestion pipeline and a conversational chat interface. For deep technical details regarding the tools, frameworks, and graph topology, please refer to `ARCHITECTURE.md`.

## Configuration

System parameters are dynamically driven via **`config.json`**. The project-level `config.json` at the repository root is loaded by **default** — no flag required. You can override this by passing a custom path via `--config` or `-c` at runtime. Adjust chunk parsing logic, LLM temperatures, debug modes, and your target PDF document paths.

You must also configure a local `env/.env` file:
```env
OPENAI_API_KEY=your_openai_key
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=password
```

## Execution

**1. Install Dependencies**
```powershell
pip install -r requirements.txt
```

**2. Ingestion Pipeline**
Extract entities and relationships into Neo4j.
```powershell
# Default usage (uses path from config.json or data/commercial_property_insurance.pdf)
python graph_rag_pipeline.py --config ./config.json --data-path ./my_other_policy.pdf

```

**3. Conversational AI Query Interface**
Query your knowledge graph using natural human language.
```powershell
python chatbot.py --config ./config.json
```

## Example Usage

**You:** *"What is the main policy process?"*

**Bot:** The main policy process is the **Policy Issuance Lifecycle**, which represents the operational heartbeat of commercial property underwriting. This lifecycle transitions from a conceptual risk assessment to a legally binding insurance contract, ensuring that policy issuance aligns with the client's risk appetite and operational realities. It involves several key stages, including submission and underwriting workflow, rating and premium calculation, policy generation and endorsements, and claims processing.

📄 *Source: Page(s) p.1, p.4, p.6, p.9, p.11, p.35, p.40*

---

**You:** *"What steps are involved?"*

**Bot:** The steps involved in the **Commercial Property Lifecycle** include:

1. Identify physical and operational assets
2. Categorize assets
3. Evaluate assets
4. Establish definitions of property interests
5. Make underwriting decisions
6. Issue policies
7. Adjust claims

📄 *Source: Page(s) p.2, p.8, p.39*