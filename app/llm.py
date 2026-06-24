#initialising the LLM models (Ollama for now running locally)
from langchain_ollama import ChatOllama
from app.config import settings

llm = ChatOllama(
    model=settings.model_name,
    base_url=settings.ollama_base_url,
    temperature=settings.temperature,
    num_predict=settings.max_tokens, #unlike LLMs like OpenAI, Ollama uses num_predict instead of max tokens
    reasoning=False, #disabling the <think> tags by default
)