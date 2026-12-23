"""Prefer supported local interpretations. Remote ambiguity cannot reset a session."""
from .rule_based_parser import RuleBasedParser
from .schemas import ParsedIntent


class IntentParser:
    def __init__(self,resolver,provider):
        self.local = RuleBasedParser(resolver)
        self.provider = provider
        self.force_provider = False

    def parse(self,message):
        parsed = self.local.parse_intent(message)
        if self.provider.name=="rule_based":
            return parsed,"rule_based",[]
        if not self.provider.is_available():
            return parsed,"rule_based",["Provider unavailable. Offline mode active."]
        if not self.force_provider and (parsed.unsupported or not parsed.needs_clarification or message.startswith("/")):
            return parsed,"rule_based",[]
        try:
            result = self.provider.parse_intent(message)
            result = ParsedIntent.model_validate(result.model_dump())
            if result.clear_preferences or any(i in result.intents for i in ("reset_session","history")):
                raise ValueError("Use explicit local commands")
            if any(r.title and r.title.casefold() not in message.casefold() for r in result.references):
                raise ValueError("Unmentioned movie")
            if parsed.unsupported and result.unsupported!=parsed.unsupported:
                raise ValueError("Provider dropped an unsupported constraint")
            if result.action and not result.references:
                raise ValueError("Missing feedback target")
            return result,self.provider.name,[]
        except Exception:
            return parsed,"rule_based",["Provider failed validation or was unavailable. Offline mode active."]
