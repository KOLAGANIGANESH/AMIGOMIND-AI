import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class MultiAgentConfig(BaseSettings):
    """Configuration for the Multi-Agent System."""
    
    # API Keys (Loaded from .env automatically by BaseSettings)
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    openrouter_api_key: str = os.getenv("OPENROUTER_API_KEY", "")
    
    # Provider Fallback Strategy
    primary_provider: str = "groq/llama-3.3-70b-versatile"
    fallback_provider_1: str = "gemini/gemini-2.5-pro"
    fallback_provider_2: str = "openrouter/auto"
    
    # Database / Memory
    vector_db_path: str = "./chroma_db"
    
    class Config:
        env_file = ".env"
        extra = "ignore"

config = MultiAgentConfig()
