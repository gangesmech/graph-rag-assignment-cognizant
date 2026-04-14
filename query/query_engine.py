import os
from dotenv import load_dotenv
from langchain_neo4j import Neo4jGraph, GraphCypherQAChain
from langchain_openai import ChatOpenAI
from core.config import LLM_MODEL, LLM_TEMPERATURE, DEBUG_MODE, CYPHER_PROMPT_PATH
from langchain_core.prompts.prompt import PromptTemplate
from core.file_utils import load_prompt

load_dotenv("env/.env")

# 1. Establish Langchain Neo4j Connection
graph = Neo4jGraph(
    url=os.getenv("NEO4J_URI"),
    username=os.getenv("NEO4J_USERNAME"),
    password=os.getenv("NEO4J_PASSWORD"),
    database=os.getenv("NEO4J_DB", "neo4j"),
    refresh_schema=False
)


# Load custom schema prompt dynamically
CYPHER_PROMPT = PromptTemplate(
    input_variables=["schema", "question"], 
    template=load_prompt(CYPHER_PROMPT_PATH)
)

llm = ChatOpenAI(temperature=LLM_TEMPERATURE, model=LLM_MODEL)

chain = GraphCypherQAChain.from_llm(
    cypher_prompt=CYPHER_PROMPT,
    cypher_llm=llm,
    qa_llm=llm,
    graph=graph,
    verbose=DEBUG_MODE,
    allow_dangerous_requests=True,
    return_intermediate_steps=True
)

def query_graph(user_query: str) -> str:
    """
    Translates natural language user intent to Graph Cypher, fetches nodes/chunks, 
    and returns a Generative AI summarized response with page citations.

    Args:
        user_query (str): The raw English text inputted by the user in the CLI.

    Returns:
        str: The synthesized conversational answer with source page citations where available.
    """
    try:
        response = chain.invoke({"query": user_query})
        answer = response["result"]

        # Extract unique page citations from intermediate graph context rows
        # LangChain returns intermediate_steps as:
        # [{"query": "<cypher>"}, {"context": [<rows>]}]
        intermediate = response.get("intermediate_steps", [])

        context_rows = []
        for step in intermediate:
            if isinstance(step, dict) and "context" in step:
                context_rows = step["context"]
                break
            elif isinstance(step, list):
                context_rows = step
                break

        pages = sorted({
            row["Page"]
            for row in context_rows
            if isinstance(row, dict) and row.get("Page") is not None
        })

        if pages:
            citation = ", ".join(f"p.{p}" for p in pages)
            answer += f"\n\n📄 *Source: Page(s) {citation}*"

        return answer
    except Exception as e:
        return f"I encountered an error while synthesizing the Neo4j graph: {str(e)}"