import os
import logging
from typing import Any, Dict, List
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from config import config

logger = logging.getLogger(__name__)

class AIEngine:
    """Core engine for LLM interactions with automatic fallback."""
    
    def __init__(self):
        # Set environment variables for providers
        if config.gemini_api_key:
            os.environ["GEMINI_API_KEY"] = config.gemini_api_key
        if config.groq_api_key:
            os.environ["GROQ_API_KEY"] = config.groq_api_key
        if config.openrouter_api_key:
            os.environ["OPENROUTER_API_KEY"] = config.openrouter_api_key

    def get_llm(self, model_name: str = None, temperature: float = 0.7) -> Any:
        """Get the appropriate LangChain Chat model based on prefix."""
        primary = model_name or config.primary_provider
        
        if primary.startswith("gemini/"):
            model = primary.split("gemini/")[1]
            return ChatGoogleGenerativeAI(model=model, temperature=temperature)
            
        elif primary.startswith("groq/"):
            model = primary.split("groq/")[1]
            return ChatGroq(model_name=model, temperature=temperature)
            
        elif primary.startswith("openrouter/"):
            model = primary.split("openrouter/")[1]
            if model == "auto":
                model = "anthropic/claude-3-haiku" # Provide a solid default if auto
            return ChatOpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=config.openrouter_api_key,
                model=model,
                temperature=temperature
            )
        else:
            # Fallback to OpenAI API format
            return ChatOpenAI(model=primary, temperature=temperature)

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
