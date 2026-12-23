"""Validated chat settings. Never print environment contents."""
import os
from typing import Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field, SecretStr
from src.utils.model_utils import ROOT, read


class Settings(BaseModel):
    llm_provider: Literal["rule_based","openai","ollama"] = "rule_based"
    openai_api_key: SecretStr = SecretStr("")
    openai_model: str = ""
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = ""
    llm_timeout_seconds: float = Field(15,gt=0,le=120)
    llm_max_retries: int = Field(2,ge=0,le=4)
    session_ttl_minutes: int = Field(60,gt=0)
    max_history_messages: int = Field(20,ge=2,le=500)
    default_top_k: int = Field(10,ge=1,le=50)
    dislike_penalty: float = Field(.2,ge=0,le=1)
    log_raw_chat: Literal[False] = False
    fuzzy_threshold: int = Field(78,ge=0,le=100)
    suggestion_threshold: int = Field(64,ge=0,le=100)
    max_choices: int = Field(8,ge=1,le=20)
    max_message_chars: int = Field(1200,gt=0)

    @classmethod
    def load(cls):
        load_dotenv(ROOT/".env",override=False)
        data = read(ROOT/"config/conversation_config.json")
        data.update({k:os.environ[k.upper()] for k in cls.model_fields if k.upper() in os.environ})
        if str(data.get("log_raw_chat","false")).lower() in ("false","0"):
            data["log_raw_chat"] = False
        try:
            return cls(**data)
        except ValueError:
            raise ValueError("Check conversation settings. Raw chat logging must be off.") from None
