"""Only symbolic actions, titles and displayed positions can cross the parser boundary."""
from datetime import datetime, timezone
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

ID = Annotated[int, Field(gt=0)]
Year = Annotated[int, Field(ge=1870,le=2100)]
Text = Annotated[str, Field(min_length=1,max_length=250)]
Genre = Literal["Action","Adventure","Animation","Children","Comedy","Crime","Documentary",
                "Drama","Fantasy","Film-Noir","Horror","IMAX","Musical","Mystery","Romance",
                "Sci-Fi","Thriller","War","Western"]
Intent = Literal["recommend_movies","recommend_similar","add_favorite","dislike_movie",
    "mark_seen","skip_movie","include_genre","exclude_genre","remove_filter","set_year_range",
    "update_preferences","explain_recommendation","show_preferences","show_recommendations",
    "more_recommendations","reset_session","clarify_movie","help","greeting","unknown","history"]
Action = Literal["LIKE","DISLIKE","SEEN","SKIP","WHY"]
Operation = Literal["add","remove","replace","clear","keep"]
Metadata = Literal["Runtime","Language","Cast","Director","Plot","Streaming","Awards"]


def now():
    return datetime.now(timezone.utc)


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid",strict=True,str_strip_whitespace=True)


class UserPreferences(Strict):
    liked_movie_ids: list[ID] = Field(default_factory=list)
    disliked_movie_ids: list[ID] = Field(default_factory=list)
    seen_movie_ids: list[ID] = Field(default_factory=list)
    skipped_movie_ids: list[ID] = Field(default_factory=list)
    seed_movie_ids: list[ID] = Field(default_factory=list)
    excluded_movie_ids: list[ID] = Field(default_factory=list)
    preferred_genres: list[Genre] = Field(default_factory=list)
    required_genres: list[Genre] = Field(default_factory=list)
    genre_logic: Literal["AND","OR"] = "AND"
    excluded_genres: list[Genre] = Field(default_factory=list)
    minimum_year: Year | None = None
    maximum_year: Year | None = None
    maximum_runtime_minutes: ID | None = None
    preferred_languages: list[Text] = Field(default_factory=list)


class PreferenceUpdate(Strict):
    field: Literal["preferred_genres","required_genres","excluded_genres","minimum_year",
        "maximum_year","maximum_runtime_minutes","preferred_languages","genre_logic"]
    operation: Operation
    value: list[Text] | int | Literal["AND","OR"] | None = None

    @model_validator(mode="after")
    def valid(self):
        if self.operation in ("clear","keep"):
            if self.value is not None:
                raise ValueError("Unexpected value")
        else:
            if self.value is None:
                raise ValueError("Missing value")
            UserPreferences.model_validate({self.field:self.value})
            if self.operation in ("add","remove") and not isinstance(self.value,list):
                raise ValueError("Use replace or clear for scalar fields")
        return self


class MovieReference(Strict):
    title: Text | None = None
    position: ID | Literal["last","ambiguous"] | None = None

    @model_validator(mode="after")
    def one(self):
        if (self.title is None)==(self.position is None):
            raise ValueError("Specify one movie reference")
        return self


class ParsedIntent(Strict):
    intents: list[Intent] = Field(min_length=1,max_length=10)
    references: list[MovieReference] = Field(default_factory=list,max_length=20)
    updates: list[PreferenceUpdate] = Field(default_factory=list,max_length=30)
    action: Action | None = None
    undo: bool = False
    clear_preferences: bool = False
    top_k: Annotated[int,Field(ge=1,le=50)] | None = None
    unsupported: Metadata | None = None
    needs_clarification: bool = False


class ConversationMessage(Strict):
    role: Literal["user","assistant"]
    text: str


class Pending(Strict):
    request: ParsedIntent
    resolved: list[ID]
    choices: list[ID]


class ConversationState(UserPreferences):
    session_id: Text
    user_id: ID | None = None
    last_recommendation_ids: list[ID] = Field(default_factory=list)
    last_recommendation_evidence: dict[int,dict] = Field(default_factory=dict)
    conversation_history: list[ConversationMessage] = Field(default_factory=list)
    pending_clarification: Pending | None = None
    created_at: datetime = Field(default_factory=now)
    updated_at: datetime = Field(default_factory=now)
    displayed: list[ID] = Field(default_factory=list)
    revision: int = 0
    web_strategy: Literal["auto","content","popularity","hybrid","collaborative"] = "auto"
    web_count: int = Field(10,ge=1,le=20)
    debug_changes: dict = Field(default_factory=dict)


class RecommendationRequest(Strict):
    session_id: Text
    top_k: Annotated[int,Field(ge=1,le=50)] = 10


class RecommendationResponse(Strict):
    rank: ID
    movieId: ID
    title: Text
    genres: list[Genre]
    year: Year | None
    score: float = Field(allow_inf_nan=False)
    model: str
    evidence: dict
    explanation: str


class ExplanationRequest(Strict):
    session_id: Text
    movie_id: ID


class FeedbackRequest(ExplanationRequest):
    action: Action
    undo: bool = False


class ChatResponse(Strict):
    session_id: Text
    message: str
    intent: Intent
    recommendations: list[RecommendationResponse] = Field(default_factory=list)
    active_preferences: dict = Field(default_factory=dict)
    active_filters: dict = Field(default_factory=dict)
    needs_clarification: bool = False
    clarification_options: list[str] = Field(default_factory=list)
    provider_used: str = "rule_based"
    warnings: list[str] = Field(default_factory=list)
