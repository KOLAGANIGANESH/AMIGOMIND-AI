import logging
from pathlib import Path
from pydantic import BaseModel
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = DATA_DIR / "uploads"
CHROMA_DIR = DATA_DIR / "chroma"
REPORTS_DIR = DATA_DIR / "reports"
CACHE_DIR = DATA_DIR / "cache"

VOICE_DIR = DATA_DIR / "voice"

for _d in (UPLOADS_DIR, CHROMA_DIR, REPORTS_DIR, CACHE_DIR, VOICE_DIR):
    _d.mkdir(parents=True, exist_ok=True)

def setup_logging() -> logging.Logger:
    log = logging.getLogger("amigomind")
    if not log.handlers:
        log.setLevel(logging.INFO)
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s │ %(levelname)-7s │ %(message)s", datefmt="%H:%M:%S"))
        log.addHandler(handler)
    return log

logger = setup_logging()

class ModelConfig(BaseModel):
    model_id: str
    provider: str
    display_name: str
    context_window: int = 8192
    requires_key: str = ""

AVAILABLE_MODELS: dict[str, ModelConfig] = {
    "gemini/gemini-2.5-flash": ModelConfig(model_id="gemini/gemini-2.5-flash", provider="gemini", display_name="Gemini 2.5 Flash", context_window=1_048_576, requires_key="GEMINI_API_KEY"),
    "gemini/gemini-2.5-pro": ModelConfig(model_id="gemini/gemini-2.5-pro", provider="gemini", display_name="Gemini 2.5 Pro", context_window=1_048_576, requires_key="GEMINI_API_KEY"),
    "groq/llama-3.3-70b-versatile": ModelConfig(model_id="groq/llama-3.3-70b-versatile", provider="groq", display_name="Llama 3.3 70B", requires_key="GROQ_API_KEY"),
}

load_dotenv(BASE_DIR / ".env")

class AppSettings(BaseSettings):
    gemini_api_key: str = ""
    groq_api_key: str = ""
    openrouter_api_key: str = ""
    tavily_api_key: str = ""
    apify_api_token: str = ""
    searchapi_api_key: str = ""
    serpapi_api_key: str = ""
    elevenlabs_api_key: str = ""
    deepgram_api_key: str = ""
    default_model: str = "gemini/gemini-2.5-flash"
    model_config = {"env_file": str(BASE_DIR / ".env"), "extra": "ignore"}
