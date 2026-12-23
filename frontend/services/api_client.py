"""Server-side HTTP client. Only idempotent reads can retry."""
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from pydantic import TypeAdapter
from backend.schemas.responses import Health,Snapshot,Answer,Movie,Results,Models,Analytics


class APIError(Exception):
    def __init__(self,message,code="CONNECTION"):
        super().__init__(message)
        self.code = code


class APIClient:
    def __init__(self,url,timeout=60):
        self.url,self.timeout = url.rstrip("/"),timeout
        self.http = requests.Session()
        self.http.trust_env = False
        self.http.mount("http://",HTTPAdapter(max_retries=Retry(total=1,connect=0,read=1,
            status_forcelist=(502,503,504),allowed_methods={"GET"},backoff_factor=.1)))

    def call(self,path,schema,data=None,params=None):
        try:
            r = self.http.request("GET" if data is None else "POST",self.url+path,json=data,
                                  params=params,timeout=(3,self.timeout))
            obj = r.json()
            if not r.ok:
                raise APIError(obj.get("message","Service unavailable. Try again."),obj.get("error_code","SERVICE"))
            if schema==list[str]:
                return TypeAdapter(schema).validate_python(obj)
            return schema.model_validate(obj).model_dump(mode="json")
        except requests.RequestException:
            raise APIError("Cannot reach CineMind. Check the backend and retry.") from None
        except (ValueError,AttributeError):
            raise APIError("Unexpected server response. Check the backend version.") from None

    def health_check(self):
        return self.call("/health",Health)

    def create_session(self,user_id=None):
        return self.call("/session",Snapshot,dict(user_id=user_id))

    def get_session(self,sid):
        return self.call("/session/"+sid,Snapshot)

    def get_recommendations(self,sid,**options):
        return self.call("/recommend",Answer,dict(session_id=sid,**options))

    def send_chat_message(self,sid,message,**options):
        return self.call("/chat",Answer,dict(session_id=sid,message=message,**options))

    def submit_feedback(self,sid,movie_id,action,undo=False):
        return self.call("/feedback",Answer,dict(session_id=sid,movie_id=movie_id,action=action,undo=undo))

    def reset_session(self,sid):
        return self.call("/reset",Snapshot,dict(session_id=sid))

    def search_movies(self,q="",**params):
        return self.call("/movies/search",Results,params=dict(q=q,**params))

    def get_movie_details(self,movie_id):
        return self.call(f"/movies/{movie_id}",Movie)

    def get_genres(self):
        return self.call("/genres",list[str])

    def get_models(self):
        return self.call("/models",Models)

    def get_analytics(self):
        return self.call("/analytics",Analytics)
