import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MODEL_NAME: str = "llama-3.3-70b-versatile"
    GROQ_API_KEY: str = ""
    
    MEMORY_FILE: str = "memory_store.json"
    INDEX_FILE: str = "memory.index"
    LINK_FILE: str = "memory_links.json"
    
    DOCUMENTS_DIR: str = "documents"
    MEMORY_DIR: str = "memory"
    
    TOKEN_FILE: str = "token.pkl"
    CREDENTIALS_FILE: str = "credentials.json"

    class Config:
        env_file = ".env"

# Create a global settings instance
settings = Settings()
