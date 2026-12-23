"""Public response contracts exclude model objects and raw history."""
from datetime import datetime
from pydantic import BaseModel
from src.conversation.schemas import RecommendationResponse


class Failure(BaseModel):
    success: bool = False
    error_code: str
    message: str
    request_id: str


class Health(BaseModel):
    status: str
    version: str
    app_name: str
    model_ready: bool
    catalog_ready: bool
    active_model: str | None
    conversation_provider: str
    offline_fallback: bool
    catalog_version: str | None


class Movie(BaseModel):
    movieId: int
    title: str
    clean_title: str
    genres: list[str]
    year: int | None
    training_count: int
    training_average: float | None
    positive_count: int


class Ranked(RecommendationResponse):
    training_count: int
    training_average: float | None


class Results(BaseModel):
    total: int
    movies: list[Movie]


class Snapshot(BaseModel):
    session_id: str
    user_id: int | None
    created_at: datetime
    active_preferences: dict
    active_filters: dict
    profile: dict
    recommendations: list[Ranked]
    last_recommendation_ids: list[int]
    strategy: str
    model_used: str | None
    count: int
    top_k: int


class Answer(Snapshot):
    message: str
    intent: str
    needs_clarification: bool
    clarification_options: list[str]
    provider_used: str
    warnings: list[str]
    processing_ms: float


class Models(BaseModel):
    available: list[str]
    selected: str
    configuration: dict
    users: list[int]


class Analytics(BaseModel):
    dataset: dict
    training: dict
    selected: str
    validation: list[dict]
    final: list[dict] = []
    weights: list[dict]
    configuration: dict
