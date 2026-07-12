import os
from typing import Any, Optional, List, Dict
import streamlit as st

from .config import AppSettings

# Dummy class to emulate OpenAI/litellm response structure
class DummyMessage:
    def __init__(self, content):
        self.content = content

class DummyChoice:
    def __init__(self, message):
        self.message = message

class DummyResponse:
    def __init__(self, content):
        self.choices = [DummyChoice(DummyMessage(content))]

class IntelligentRouter:
    """Handles LLM routing using native Langchain (replaced litellm for stability)."""
    
    def __init__(self, settings: AppSettings):
        self.settings = settings
        self.selected_model = settings.default_model
        
        # Ensure secrets are in os.environ for Langchain
        try:
            for k, v in st.secrets.items():
                if isinstance(v, str):
                    os.environ[k] = v
        except Exception:
            pass
            
        if settings.gemini_api_key: os.environ["GEMINI_API_KEY"] = settings.gemini_api_key
        if settings.groq_api_key: os.environ["GROQ_API_KEY"] = settings.groq_api_key
        if settings.openrouter_api_key: os.environ["OPENROUTER_API_KEY"] = settings.openrouter_api_key

    def completion(self, messages: List[Dict[str, Any]], model_id: Optional[str] = None, stream: bool = False, temperature: float = 0.7) -> Any:
        mid = model_id or self.selected_model
        
        try:
            # Convert dict messages to Langchain BaseMessage
            from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
            lc_messages = []
            for m in messages:
                role = m.get("role")
                content = m.get("content", "")
                if role == "system": lc_messages.append(SystemMessage(content=content))
                elif role == "assistant": lc_messages.append(AIMessage(content=content))
                else: lc_messages.append(HumanMessage(content=content))

            # Initialize model natively
            if mid.startswith("gemini/"):
                from langchain_google_genai import ChatGoogleGenerativeAI
                model_name = mid.split("gemini/")[1]
                # Map standard API key variable for google genai
                google_api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
                llm = ChatGoogleGenerativeAI(model=model_name, temperature=temperature, google_api_key=google_api_key)
            elif mid.startswith("groq/"):
                from langchain_groq import ChatGroq
                model_name = mid.split("groq/")[1]
                llm = ChatGroq(model_name=model_name, temperature=temperature)
            else:
                from langchain_openai import ChatOpenAI
                llm = ChatOpenAI(model=mid, temperature=temperature)
                
            response = llm.invoke(lc_messages)
            
            # Emulate litellm/OpenAI response object
            return DummyResponse(response.content)
            
        except Exception as e:
            raise RuntimeError(f"LLM Completion failed for model {mid}: {e}")
