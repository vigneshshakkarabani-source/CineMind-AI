"""Local-only Ollama JSON extraction without automatic downloads."""
from urllib.parse import urlsplit
import httpx
from .base_provider import BaseProvider
from .prompts import messages


class OllamaProvider(BaseProvider):
    name = "ollama"

    def is_available(self):
        s = self.settings
        parsed = urlsplit(s.ollama_base_url)
        return bool(s.ollama_model.strip() and parsed.scheme in ("http","https") and
                    parsed.hostname in ("localhost","127.0.0.1","::1") and not parsed.username)

    def health_check(self):
        if not self.is_available():
            return False
        try:
            data = httpx.get(self.settings.ollama_base_url.rstrip("/")+"/api/tags",
                             timeout=self.settings.llm_timeout_seconds,trust_env=False)
            data.raise_for_status()
            return any(m["name"] in (self.settings.ollama_model,self.settings.ollama_model+":latest")
                       for m in data.json()["models"])
        except (httpx.HTTPError,ValueError,KeyError,TypeError):
            return False

    def request(self,text):
        s = self.settings
        result = httpx.post(s.ollama_base_url.rstrip("/")+"/api/chat",timeout=s.llm_timeout_seconds,
            trust_env=False,json={"model":s.ollama_model,"stream":False,"format":"json",
                                  "messages":messages(text)})
        result.raise_for_status()
        return result.json()["message"]["content"]
