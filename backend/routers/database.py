import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient, AsyncQdrantClient
from supabase import create_client, Client as SupabaseClient

from llama_index.llms.google_genai import GoogleGenAI
from llama_index.core import VectorStoreIndex, Settings
from llama_index.vector_stores.qdrant import QdrantVectorStore
from llama_index.embeddings.google_genai import GoogleGenAIEmbedding

load_dotenv()

supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_KEY")
supabase: SupabaseClient = create_client(supabase_url, supabase_key) if supabase_url and supabase_key else None

qdrant_client = QdrantClient(url=os.getenv("QDRANT_URL"), api_key=os.getenv("QDRANT_API_KEY"))
qdrant_aclient = AsyncQdrantClient(url=os.getenv("QDRANT_URL"), api_key=os.getenv("QDRANT_API_KEY"))

FALLBACK_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.7-flash",
    "gemini-3.8-flash",
]

RETRYABLE_ERROR_MARKERS = (
    "429",
    "ResourceExhausted",
    "Quota exceeded",
    "503",
    "UNAVAILABLE",
    "ServerError",
)


def is_retryable_llm_error(err: Exception) -> bool:
    """Return True when an LLM call fails due to transient quota or availability errors."""
    err_str = str(err)
    return any(marker in err_str for marker in RETRYABLE_ERROR_MARKERS)


def create_gemini_llm(model_name: str, api_key: str | None) -> GoogleGenAI:
    """Create a GoogleGenAI LLM with internal retries disabled for fast model fallback."""
    return GoogleGenAI(model=model_name, api_key=api_key, max_retries=0)