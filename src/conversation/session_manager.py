"""Copy-on-read memory with revision checks and atomic replacement."""
from datetime import timedelta
from threading import RLock
from uuid import uuid4
from .schemas import ConversationState, now


class SessionManager:
    def __init__(self,ttl_minutes=60,max_history_messages=20,clock=now):
        self.ttl = timedelta(minutes=ttl_minutes)
        self.limit = max_history_messages
        self.clock = clock
        self.lock = RLock()
        self.sessions = {}

    def cleanup_expired_sessions(self):
        with self.lock:
            old = [k for k,v in self.sessions.items() if self.clock()-v.updated_at>=self.ttl]
            for k in old:
                del self.sessions[k]
            return len(old)

    def create_session(self,user_id=None):
        with self.lock:
            self.cleanup_expired_sessions()
            sid = uuid4().hex
            self.sessions[sid] = ConversationState(session_id=sid,user_id=user_id,
                created_at=self.clock(),updated_at=self.clock())
            return sid

    def session_exists(self,session_id):
        with self.lock:
            self.cleanup_expired_sessions()
            return session_id in self.sessions

    def get_session(self,session_id):
        with self.lock:
            if not self.session_exists(session_id):
                raise KeyError("Unknown or expired session")
            return self.sessions[session_id].model_copy(deep=True)

    def update_session(self,state):
        with self.lock:
            old = self.get_session(state.session_id)
            if old.revision!=state.revision or old.user_id!=state.user_id:
                raise ValueError("Stale session")
            new = ConversationState.model_validate(state.model_dump())
            new.conversation_history = new.conversation_history[-self.limit:]
            new.updated_at = self.clock()
            new.revision += 1
            self.sessions[new.session_id] = new
            return new.model_copy(deep=True)

    def reset_session(self,session_id):
        old = self.get_session(session_id)
        return self.update_session(ConversationState(session_id=session_id,user_id=old.user_id,
            revision=old.revision,created_at=old.created_at))

    def delete_session(self,session_id):
        with self.lock:
            return self.sessions.pop(session_id,None) is not None

    def get_conversation_history(self,session_id):
        return self.get_session(session_id).conversation_history
