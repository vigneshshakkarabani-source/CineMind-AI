"""Opt-in OpenAI intent extraction. No network readiness probe."""
from openai import OpenAI
from .base_provider import BaseProvider
from .prompts import messages


class OpenAIProvider(BaseProvider):
    name = "openai"

    def is_available(self):
        s = self.settings
        return bool(s.openai_api_key.get_secret_value().strip() and s.openai_model.strip())

    def request(self,text):
        s = self.settings
        with OpenAI(api_key=s.openai_api_key.get_secret_value(),timeout=s.llm_timeout_seconds,
                    max_retries=0,base_url="https://api.openai.com/v1") as client:
            result = client.chat.completions.create(model=s.openai_model,messages=messages(text),
                response_format={"type":"json_object"})
            return result.choices[0].message.content
