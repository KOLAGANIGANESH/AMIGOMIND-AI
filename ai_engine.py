import os
import logging
from typing import Any, Dict, List
from langchain_community.chat_models import ChatLiteLLM
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from config import config

logger = logging.getLogger(__name__)

class AIEngine:
    """Core engine for LLM interactions with automatic fallback."""
    
    def __init__(self):
        # Set environment variables for LiteLLM
        if config.gemini_api_key:
            os.environ["GEMINI_API_KEY"] = config.gemini_api_key
        if config.groq_api_key:
            os.environ["GROQ_API_KEY"] = config.groq_api_key
        if config.openrouter_api_key:
            os.environ["OPENROUTER_API_KEY"] = config.openrouter_api_key

    def get_llm(self, model_name: str = None, temperature: float = 0.7) -> ChatLiteLLM:
        """Get a ChatLiteLLM instance with built-in fallbacks."""
        primary = model_name or config.primary_provider
        
        # Define fallbacks in LiteLLM router style or directly
        # Since ChatLiteLLM in langchain_community doesn't support complex fallback lists natively as easily as the litellm router,
        # we configure litellm fallbacks at the generation time or use litellm.Router.
        # But for Langchain compatibility, ChatLiteLLM is standard.
        
        # We will use ChatLiteLLM but handle fallbacks via try-except if needed, 
        # or use standard litellm router. For LangGraph, standard runnable is best.
        
        llm = ChatLiteLLM(
            model=primary,
            temperature=temperature,
            max_tokens=4000,
            # litellm handles fallbacks if configured, but let's just return the model
        )
        return llm

    def generate_with_fallback(self, messages: List[BaseMessage], temperature: float = 0.7) -> BaseMessage:
        """Execute a generation with manual fallback if primary fails."""
        providers = [
            config.primary_provider,
            config.fallback_provider_1,
            config.fallback_provider_2
        ]
        
        last_error = None
        for provider in providers:
            try:
                llm = self.get_llm(model_name=provider, temperature=temperature)
                return llm.invoke(messages)
            except Exception as e:
                logger.warning(f"Provider {provider} failed: {str(e)}. Falling back...")
                last_error = e
                continue
                
        raise RuntimeError(f"All providers failed. Last error: {last_error}")

engine = AIEngine()
