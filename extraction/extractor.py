import os
from pydantic import BaseModel, Field
from typing import List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
from core.config import LLM_MODEL, LLM_TEMPERATURE, EXTRACTION_PROMPT_PATH
from models.schema import GraphData
from core.file_utils import load_prompt

load_dotenv("env/.env")
llm = ChatOpenAI(model=LLM_MODEL, temperature=LLM_TEMPERATURE)


entity_prompt = PromptTemplate.from_template(load_prompt(EXTRACTION_PROMPT_PATH))
structured_llm = llm.with_structured_output(GraphData)

def extract_graph(text: str) -> dict | None:
    """
    Extracts entities and relationships mathematically using Pydantic Structured Outputs.

    Leverages OpenAI and unified process instruction bounds to parse complex insurance text
    into discrete Entity, Process, and Relationship tracking loops.

    Args:
        text (str): The isolated string chunk of raw extracted NLP.

    Returns:
        dict | None: Dictionary matching the root node mappings of the structural Neo4j API; 
        returns None if unstructured context faults during interpretation.
    """
    try:
        response = structured_llm.invoke(entity_prompt.format(input=text))
        return response.model_dump()
    except Exception as e:
        print(f"Extraction error: {e}")
        return None