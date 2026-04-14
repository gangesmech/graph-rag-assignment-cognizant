# Graph RAG Architecture – Commercial Property Insurance

## 1. Objective

Transform an unstructured insurance document into a **structured knowledge graph** and enable **context-aware querying** using a Graph RAG query interface.

---

## 2. High-Level Flow

```
PDF → Page-wise Parsing → Cleaning & Chunking → LLM Extraction → Graph (Neo4j) → Query Engine (Graph RAG)
```

---

## 3. Key Design Principles

* **Incremental Ingestion**: Document processed page-by-page (avoids full document embedding)
* **Structured Knowledge Extraction**: Entities, relationships, and process flows are extracted using LLM
* **Graph-first Design**: Knowledge stored in Neo4j for relationship-aware querying
* **Separation of Concerns**:

  * Ingestion
  * Extraction
  * Persistence
  * Query
* **Parameterized LLMOps Design**:

  * Configuration-driven architecture (prompts, models, thresholds)
  * Designed for extensibility beyond current stack (e.g., alternate graph DB, local LLMs)
---

## 4. Architecture Components

### 🔹 Ingestion Layer

* Parses PDF using Unstructured
* Groups content per page
* Applies data cleaning and filtering
* Splits large pages into chunks (to avoid token overflow)

---

### 🔹 Extraction Layer

* Uses LLM (GPT-4o-mini) to extract:

  * Entities (Policy, Claim, Coverage, Risk)
  * Relationships (covers, filed_for, impacts)
  * Process steps (claim flow, underwriting)

---

### 🔹 Persistence Layer

* Stores structured data in Neo4j
* Uses MERGE to avoid duplication
* Maintains relationships between entities

---

### 🔹 Query Layer (Graph RAG)

* User question → LLM generates Cypher query
* Query executed on Neo4j
* Results passed back to LLM for final answer generation

---

## 5. Data Processing Strategy

* Page-wise ingestion (constraint compliance)
* Semantic parsing using Unstructured
* Chunking with overlap (no data loss)
* Data cleaning to remove noise
* Fault-tolerant extraction (skips invalid responses)

---

## 6. Tools Used

* LLM: OpenAI GPT-4o-mini

* Graph DB: Neo4j

* Parsing: Unstructured

* Framework: LangChain

* **Prompt Paths (Config-driven)**:

  * `--cypher-prompt` → overrides query generation prompt
  * `--extraction-prompt` → overrides extraction prompt

---

## 7. Key Strengths

* Handles complex relationships (Graph RAG vs normal RAG)
* Avoids token overflow via chunking
* Maintains data provenance (page-level traceability)
* Modular and extensible architecture

---

## 8. Assumptions

* Input document is text-based (no OCR required)
* Partial extraction is acceptable for MVP (system remains functional even if some pages fail extraction)
* LLM responses may be imperfect (handled via fallback)

---

## 9. Constraints

* Full document ingestion is avoided
* Processing is incremental (page/chunk level)
* System optimized for prototype (not full production scale)

---

## 10. Engineering & LLMOps Considerations

* **Core Test Suite**:

  * Basic test coverage added for ingestion, extraction, and graph persistence
  * Ensures pipeline stability and repeatability

* **Evaluation Strategy (Next Step)**:

  * String-based evaluation planned to validate extraction and answer quality
  * Enables measurable accuracy improvements

* **Observability (Next Step)**:

  * Plan to track token usage, latency, and query performance
  * Useful for cost control and debugging

---

## 11. Future Enhancements

* Add observability (cost + latency tracking)
* Improve ontology with domain-specific schema
