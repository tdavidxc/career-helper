#API keys and model selection and parameters
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    ollama_base_url: str 
    model_name: str
    temperature: float
    max_tokens: int

    class Config:
        env_file = ".env" #linking the .env file for modular loading of parameters


settings = Settings()