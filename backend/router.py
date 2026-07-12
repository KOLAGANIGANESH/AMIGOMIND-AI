import os
from typing import Any, Optional, List, Dict

from .config import AppSettings

def configure_litellm(settings: AppSettings) -> None:
    """Configures environment variables for LiteLLM based on settings."""
    import litellm
    if settings.gemini_api_key: os.environ["GEMINI_API_KEY"] = settings.gemini_api_key
    if settings.groq_api_key: os.environ["GROQ_API_KEY"] = settings.groq_api_key
    if settings.openrouter_api_key: os.environ["OPENROUTER_API_KEY"] = settings.openrouter_api_key
    litellm.drop_params = True
    litellm.set_verbose = False

class IntelligentRouter:
    """Handles LLM routing, retries, and streaming using LiteLLM."""
    
    def __init__(self, settings: AppSettings):
        self.settings = settings
        self.selected_model = settings.default_model
        configure_litellm(settings)

    def completion(self, messages: List[Dict[str, Any]], model_id: Optional[str] = None, stream: bool = False, temperature: float = 0.7) -> Any:
        import litellm
        mid = model_id or self.selected_model
        
        # Automatic fallback strategy for resilience
        fallbacks = []
        if self.settings.gemini_api_key and mid != "gemini/gemini-2.5-flash":
            fallbacks.append("gemini/gemini-2.5-flash")
        if self.settings.groq_api_key:
            fallbacks.append("groq/llama-3.3-70b-versatile")
        
        try:
            return litellm.completion(
                model=mid, 
                messages=messages, 
                stream=stream, 
                temperature=temperature,
                fallbacks=fallbacks if not stream else None # LiteLLM fallback works better without stream or with specific config
            )
        except Exception as e:
            raise RuntimeError(f"LLM Completion failed: {e}")
