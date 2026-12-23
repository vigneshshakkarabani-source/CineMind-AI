from typing import Literal,Annotated
from fastapi import APIRouter,Query
from backend.dependencies import AppService
from backend.schemas.responses import Movie,Results
from src.conversation.schemas import Genre

router = APIRouter()
Year = Annotated[int|None,Query(ge=1870,le=2100)]
Genres = Annotated[list[Genre]|None,Query()]


@router.get("/movies/search")
def search(service:AppService,q:str=Query("",max_length=150),include:Genres=None,exclude:Genres=None,
           minimum_year:Year=None,maximum_year:Year=None,offset:int=Query(0,ge=0,le=10000),
           limit:int=Query(10,ge=1,le=40),sort:Literal["match","title","year","popular","rating","title_desc","oldest","least_votes","lowest_rating"]="match") -> Results:
    return service.catalog.search(q,include or [],exclude or [],minimum_year,maximum_year,sort,offset,limit)


@router.get("/movies/{movie_id}")
def details(movie_id:int,service:AppService) -> Movie:
    return service.catalog.get(movie_id)


@router.get("/genres")
def genres(service:AppService) -> list[str]:
    return service.catalog.genres
