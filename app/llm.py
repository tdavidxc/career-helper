#initialising the LLM models (Ollama for now running locally)
from langchain_ollama import ChatOllama
from app.config import settings

llm = ChatOllama(
    model=settings.model_name,
    base_url=settings.ollama_base_url,
    temperature=settings.temperature,
    max_tokens=settings.max_tokens,
)