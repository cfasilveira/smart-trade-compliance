import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from pydantic import BaseModel
from loguru import logger

load_dotenv()

class LLMProvider:
    def __init__(self):
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        model = os.getenv("OLLAMA_MODEL", "mistral-nemo-otimizado:latest")
        
        logger.info(f"Initializing LLM Provider with {model} at {base_url}")
        
        self.llm = ChatOllama(
            base_url=base_url,
            model=model,
            temperature=0.1, # Low temp for data extraction/structuring
        )

    def get_model(self):
        return self.llm
