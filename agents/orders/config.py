# config.py
import os
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()


@dataclass(frozen=True)
class Config:
    # --- long-term store (Qdrant) 
    redis_url: str = os.environ["REDIS_URL"] or None

    #postgres_uri: str = os.environ["POSTGRES_URI"]
    # --- long-term store (Qdrant) ---
    qdrant_url: str = os.environ["QDRANT_URL"]
    qdrant_api_key: str | None = os.getenv("QDRANT_API_KEY") or None
    qdrant_collection: str = os.getenv("QDRANT_COLLECTION", "ofbiz_o2c_memories")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "openai:text-embedding-3-small")
    embedding_dims: int = int(os.getenv("EMBEDDING_DIMS", "1536"))

    agent_model: str = os.getenv("AGENT_MODEL", "anthropic:claude-sonnet-5")
    memory_file: str = os.getenv("MEMORY_FILE", "/app/memory.md")
    skills_dir: str = os.getenv("SKILLS_DIR", "/app/skills")
    ofbiz_base_url: str = os.getenv("OFBIZ_BASE_URL", "")
    ofbiz_api_key: str = os.getenv("OFBIZ_API_KEY", "")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

CONFIG = Config()