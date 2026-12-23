"""Turn coordinator. Resolve references on the original display and commit once."""
import re
from .schemas import (ConversationMessage,ChatResponse,FeedbackRequest,ExplanationRequest,
    RecommendationRequest,RecommendationResponse,Pending,ParsedIntent,MovieReference)
from .session_manager import SessionManager
from .preference_manager import PreferenceManager
from .feedback_manager import FeedbackManager
from .context_resolver import ContextResolver
from .intent_parser import IntentParser
from .title_resolver import MovieTitleResolver
from .rule_based_parser import ACTIONS
from .response_generator import HELP,summary,snapshot
from src.llm.provider_factory import create_provider
from src.utils.config import Settings
from src.recommendation.engine import RecommendationEngine
from src.recommendation.reranker import SessionReranker


class ConversationManager:
    def __init__(self,engine=None,provider=None,settings=None):
        self.settings = settings or Settings.load()
        self.engine = engine or RecommendationEngine()
        self.sessions = SessionManager(self.settings.session_ttl_minutes,self.settings.max_history_messages)
        self.titles = MovieTitleResolver(self.engine,self.settings)
        provider = provider or self.settings.llm_provider
        if isinstance(provider,str):
            provider = create_provider(provider,self.settings,self.titles)
        self.parser = IntentParser(self.titles,provider)
        self.ranker = SessionReranker(self.engine,self.titles,self.settings.dislike_penalty)
        self.context = ContextResolver()
        self.feedback = FeedbackManager()

    def start_session(self,user_id=None):
        return self.sessions.create_session(user_id)

    def get_preferences(self,session_id):
        return PreferenceManager(self.sessions.get_session(session_id)).get_active_preferences()

    def get_history(self,session_id):
        return self.sessions.get_conversation_history(session_id)

    def reset_session(self,session_id):
        return self.sessions.reset_session(session_id)

    def end_session(self,session_id):
        return self.sessions.delete_session(session_id)

    @staticmethod
    def _reply(state,message,intent="unknown",items=None,clarify=False,options=None,
               provider="rule_based",warnings=None):
        prefs,filters = snapshot(state)
        return ChatResponse(session_id=state.session_id,message=message,intent=intent,
            recommendations=items or [],active_preferences=prefs,active_filters=filters,
            needs_clarification=clarify,clarification_options=options or [],
            provider_used=provider,warnings=warnings or [])

    def recommend(self,session_id,top_k=None):
        request = RecommendationRequest(session_id=session_id,
            top_k=self.settings.default_top_k if top_k is None else top_k)
        return self.chat(session_id,f"Show me {request.top_k} movies")

    def submit_feedback(self,session_id,movie_id,action,undo=False):
        req = FeedbackRequest(session_id=session_id,movie_id=movie_id,action=action,undo=undo)
        if req.action=="WHY":
            return self.explain_recommendation(session_id,movie_id)
        state = self.sessions.get_session(session_id)
        if movie_id not in self.engine.pop.index:
            raise ValueError("Unknown catalog ID")
        intent = ParsedIntent(intents=[ACTIONS[action]],action=action,undo=undo)
        return self._apply(state,intent,[movie_id],action,"rule_based",[])

    def explain_recommendation(self,session_id,movie_id):
        ExplanationRequest(session_id=session_id,movie_id=movie_id)
        state = self.sessions.get_session(session_id)
        return self._why(state,[movie_id],"rule_based",[])

    def _why(self,s,ids,provider,warnings):
        stored = s.last_recommendation_evidence
        if not ids or any(i not in stored for i in ids):
            return self._reply(s,"Choose a movie from the last displayed list.",clarify=True)
        text = " ".join(stored[i]["title"]+". "+stored[i]["explanation"] for i in ids)
        return self._reply(s,text,"explain_recommendation",provider=provider,warnings=warnings)

    def _commit(self,s,message,answer):
        s.conversation_history.extend([ConversationMessage(role="user",text=message),
                                      ConversationMessage(role="assistant",text=answer.message)])
        self.sessions.update_session(s)
        return answer

    def _apply(self,s,intent,ids,message,provider,warnings):
        p = PreferenceManager(s)
        if intent.clear_preferences:
            p.clear_preferences()
        for u in intent.updates:
            p.apply_update(u)
        if p.detect_conflicts():
            return self._reply(self.sessions.get_session(s.session_id),p.detect_conflicts(),clarify=True)
        p.validate_preferences()
        if s.maximum_runtime_minutes or s.preferred_languages:
            return self._reply(self.sessions.get_session(s.session_id),
                "Runtime and language are unavailable. Can I use genre or release year?",clarify=True)
        for i in ids:
            if intent.action:
                self.feedback.apply(s,i,intent.action,intent.undo)
            elif "recommend_similar" in intent.intents:
                p.mark("seed_movie_ids",i)
        more = "more_recommendations" in intent.intents
        items = self.ranker.rank(s,intent.top_k or self.settings.default_top_k,more)
        old = s.last_recommendation_evidence
        new = {r.movieId:r.model_dump() for r in items}
        s.debug_changes = dict(before=list(old),after=list(new),
            scores={i:[old.get(i,{}).get("score"),new.get(i,{}).get("score")] for i in old.keys()|new.keys()})
        s.last_recommendation_ids = list(new)
        s.last_recommendation_evidence = new
        s.displayed = list(dict.fromkeys(s.displayed+list(new)))
        s.pending_clarification = None
        text = f"Here are {len(items)} suggestions."
        if not items:
            text = ("No more unseen matches. " if more else "No matching titles. ")+summary(s)
            text += ". Would you like to widen the years or remove a genre filter?"
        answer = self._reply(s,text,intent.intents[0],items,not items,provider=provider,warnings=warnings)
        return self._commit(s,message,answer)

    def chat(self,session_id,message):
        s = self.sessions.get_session(session_id)
        if not isinstance(message,str) or not 0<len(message.strip())<=self.settings.max_message_chars:
            return self._reply(s,"Please enter a shorter, nonempty movie request.",clarify=True)
        try:
            return self._turn(s,message.strip())
        except ValueError:
            return self._reply(self.sessions.get_session(session_id),
                "Please check the dates, movie reference or count (1 to 50). Nothing changed.",clarify=True)
        except Exception:
            return self._reply(self.sessions.get_session(session_id),
                "Unable to complete that request. Your preferences are unchanged.",warnings=["Turn failed."])

    def _turn(self,s,message):
        ids = []
        pending = s.pending_clarification
        choice = re.fullmatch(r"(?:number\s*|#)?(\d+)",message.lower())
        exact = [i for i in pending.choices if self.engine.get_movie_details(i)["title"].casefold()==message.casefold()] if pending else []
        if pending and ((choice and len(choice[1])<4) or exact):
            if not exact and not 1<=int(choice[1])<=len(pending.choices):
                return self._reply(s,"Please choose a listed number.",clarify=True)
            ids = pending.resolved+[exact[0] if exact else pending.choices[int(choice[1])-1]]
            intent,provider,warnings = pending.request,"rule_based",[]
        elif pending and (re.fullmatch(r"(?:the )?(?:first|second|third|fourth|fifth|last)(?: one| movie)?",message.lower())
                          or re.fullmatch(r"number \d+",message.lower())):
            selected = self.context.resolve(self.context.references(message)[0],pending.choices)
            ids = pending.resolved+[selected]
            intent,provider,warnings = pending.request,"rule_based",[]
        elif pending and re.fullmatch(r"(?:the )?\d{4}(?: one)?",message.lower()):
            year = int(re.search(r"\d{4}",message)[0])
            options = [i for i in pending.choices if self.titles.years[i]==year]
            if len(options)!=1:
                return self._reply(s,"Please choose a listed number.",clarify=True)
            ids = pending.resolved+options
            intent,provider,warnings = pending.request,"rule_based",[]
        else:
            intent,provider,warnings = self.parser.parse(message)
        key = intent.intents[0]
        def reply(text,**kw):
            return self._reply(s,text,key,provider=provider,warnings=warnings,**kw)
        if intent.unsupported:
            return reply(intent.unsupported+" information is unavailable in this catalog. "
                         "Can I filter by genre or release year instead?",clarify=True)
        if key=="unknown" or intent.needs_clarification:
            return reply("Could you specify a movie, genre, year or displayed number?",clarify=True)
        if key=="reset_session":
            return self._reply(self.reset_session(s.session_id),"This session has been reset.",key)
        if key in ("greeting","help"):
            return reply(HELP)
        if key=="history":
            return reply("\n".join(m.role+" > "+m.text for m in s.conversation_history) or "No history yet.")
        if key=="show_preferences":
            return reply(summary(s))
        if key=="show_recommendations":
            items = [RecommendationResponse(**s.last_recommendation_evidence[i]) for i in s.last_recommendation_ids]
            return reply("Last suggestions." if items else "Ask for recommendations first.",items=items)
        for ref in intent.references[len(ids):]:
            if ref.title:
                selected,choices,question = self.titles.resolve_title(ref.title)
            else:
                try:
                    selected = self.context.resolve(ref,s.last_recommendation_ids)
                except ValueError as exc:
                    selected,choices,question = None,s.last_recommendation_ids,str(exc)
            if selected is None:
                options = [self.engine.get_movie_details(i)["title"] for i in choices]
                if choices:
                    s.pending_clarification = Pending(request=intent,resolved=ids,choices=choices)
                    self.sessions.update_session(s)
                return self._reply(s,question,"clarify_movie",clarify=True,options=options,
                                   provider=provider,warnings=warnings)
            ids.append(selected)
        s.pending_clarification = None
        if intent.action=="WHY":
            result = self._why(s,ids,provider,warnings)
            return self._commit(s,message,result) if not result.needs_clarification else result
        if (intent.action or "recommend_similar" in intent.intents) and not ids:
            return reply("Which movie do you mean?",clarify=True)
        return self._apply(s,intent,ids,message,provider,warnings)
