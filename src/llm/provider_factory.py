from .openai_provider import OpenAIProvider
from .ollama_provider import OllamaProvider
from src.conversation.rule_based_parser import RuleBasedParser


def create_provider(name,settings,resolver=None):
    if name=="rule_based":
        return RuleBasedParser(resolver)
    return {"openai":OpenAIProvider,"ollama":OllamaProvider}[name](settings)
