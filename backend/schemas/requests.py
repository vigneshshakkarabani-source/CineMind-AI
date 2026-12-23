"""Strict body contracts. Omission preserves the corresponding preference."""
from typing import Annotated, Literal
from pydantic import Field, model_validator
from src.conversation.schemas import Strict,Genre,ID,Year

SessionID = Annotated[str,Field(pattern=r"^[a-f0-9]{32}$")]
Count = Annotated[int,Field(ge=1,le=20)]
Strategy = Literal["auto","content","popularity","hybrid","collaborative"]


class Create(Strict):
    user_id: ID | None = None


class Session(Strict):
    session_id: SessionID


class Recommend(Session):
    top_k: Count = 10
    model: Strategy | None = None
    preferred_genres: list[Genre] | None = Field(None,max_length=19)
    required_genres: list[Genre] | None = Field(None,max_length=19)
    excluded_genres: list[Genre] | None = Field(None,max_length=19)
    genre_logic: Literal["AND","OR"] | None = None
    minimum_year: Year | None = None
    maximum_year: Year | None = None
    excluded_movie_ids: list[ID] | None = Field(None,max_length=200)
    favorite_movie_ids: list[ID] | None = Field(None,max_length=3)
    similar_to: ID | None = None
    more: bool = False
    clear_filters: bool = False

    @model_validator(mode="after")
    def explicit_values(self):
        for key in self.model_fields_set-{"minimum_year","maximum_year","similar_to"}:
            if getattr(self,key) is None:
                raise ValueError("Expected explicit value")
        return self


class Chat(Session):
    message: str = Field(min_length=1,max_length=1200)
    top_k: Count | None = None


class Feedback(Session):
    movie_id: ID
    action: Literal["like","dislike","skip","seen","why"]
    undo: bool = False
