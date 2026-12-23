"""Isolate each turn until inference and response validation have succeeded."""
from copy import copy
from time import monotonic, perf_counter
from src.conversation.response_generator import snapshot
from src.conversation.session_manager import SessionManager
from backend.middleware.error_handler import Problem
from backend.schemas.requests import Recommend,Chat
from backend.schemas.responses import Snapshot,Answer
from .recommendation_service import recommend


class Service:
    def __init__(self,manager,catalog):
        self.manager,self.catalog = manager,catalog

    def state(self,sid):
        try:
            return self.manager.sessions.get_session(sid)
        except KeyError:
            raise Problem(404,"SESSION_NOT_FOUND","Session missing or expired. Start a new session.") from None

    def describe(self,s,items=None):
        prefs,filters = snapshot(s)
        if items is None:
            items = [s.last_recommendation_evidence[i] for i in s.last_recommendation_ids]
        rows = []
        for item in items:
            m = self.catalog.get(item["movieId"])
            rows.append(dict(item,training_count=m["training_count"],training_average=m["training_average"]))
        return Snapshot(session_id=s.session_id,user_id=s.user_id,created_at=s.created_at,
            active_preferences=prefs,active_filters=filters,profile=self.catalog.users.get(s.user_id,{}),
            recommendations=rows,last_recommendation_ids=s.last_recommendation_ids,
            strategy=s.web_strategy,model_used=rows[0]["model"] if rows else None,count=len(rows),top_k=s.web_count)

    def turn(self,body,deadline):
        start = perf_counter()
        s = self.state(body.session_id)
        work = copy(self.manager)
        work.sessions = SessionManager(max_history_messages=work.settings.max_history_messages)
        work.sessions.sessions[s.session_id] = s.model_copy(deep=True)
        work.settings = work.settings.model_copy(update={"default_top_k":getattr(body,"top_k",None) or s.web_count})
        if isinstance(body,Recommend):
            result = recommend(work,self.catalog,s,body)
        elif isinstance(body,Chat):
            if len(body.message)>work.settings.max_message_chars:
                raise Problem(422,"INVALID_MESSAGE","Please shorten the message.")
            result = work.chat(s.session_id,body.message)
        else:
            movie = self.catalog.get(body.movie_id)
            if body.action=="why" and body.movie_id not in s.last_recommendation_ids:
                raise Problem(409,"NOT_DISPLAYED","Choose a movie from the current list.")
            result = work.submit_feedback(s.session_id,body.movie_id,body.action.upper(),body.undo)
            if body.action!="why":
                result.message = ("Undid " if body.undo else "Recorded ")+body.action+" for "+movie["title"]+". "+result.message
        if "Turn failed." in result.warnings:
            raise Problem(503,"TURN_FAILED","Could not complete the turn. Try again.")
        if len(result.recommendations)>20:
            raise Problem(422,"LIMIT","Request up to 20 movies.")
        new = work.sessions.get_session(s.session_id)
        changed = new.revision!=s.revision
        if changed and result.recommendations:
            new.web_count = getattr(body,"top_k",None) or s.web_count
        fields = self.describe(new,[r.model_dump() for r in result.recommendations]).model_dump()
        fields.update(result.model_dump(exclude={"recommendations"}))
        if fields["model_used"] and new.web_strategy not in ("auto",fields["model_used"]):
            fields["warnings"].append("Using "+fields["model_used"]+" because the requested model lacks a usable profile.")
        answer = Answer(**fields,processing_ms=(perf_counter()-start)*1000)
        if monotonic()>=deadline:
            raise Problem(504,"TIMEOUT","Time limit reached. The turn was not saved.")
        if changed:
            new.revision = s.revision
            try:
                self.manager.sessions.update_session(new)
            except (KeyError,ValueError):
                raise Problem(409,"SESSION_CHANGED","Session changed. Refresh before trying again.") from None
        return answer
