"""Bounded parsing only. Provider errors are never echoed to the viewer."""
from abc import ABC, abstractmethod
import time
import httpx
from openai import APIConnectionError, APIStatusError
from src.conversation.schemas import ParsedIntent


class BaseProvider(ABC):
    def __init__(self,settings):
        self.settings = settings

    @abstractmethod
    def is_available(self):
        pass

    def health_check(self):
        return self.is_available()

    @abstractmethod
    def request(self,text):
        pass

    def parse_intent(self,text):
        if not self.is_available():
            raise RuntimeError("Provider unavailable")
        for attempt in range(self.settings.llm_max_retries+1):
            try:
                raw = self.request(text)
                if not isinstance(raw,str) or len(raw)>16000:
                    raise ValueError("Invalid provider response")
                return ParsedIntent.model_validate_json(raw)
            except (httpx.TransportError,APIConnectionError,httpx.HTTPStatusError,APIStatusError) as exc:
                status = getattr(getattr(exc,"response",None),"status_code",None)
                if status is not None and status not in (408,429,500,502,503,504):
                    raise
                if attempt>=self.settings.llm_max_retries:
                    raise
                time.sleep(.15*2**attempt)
