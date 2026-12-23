import pandas as pd
import pytest
from src.models.popularity import PopularityRecommender
from src.models.collaborative import CollaborativeFilteringRecommender
from src.models.content_based import ContentBasedRecommender
from src.models.hybrid import HybridRecommender


@pytest.fixture
def sample():
    m = pd.DataFrame(dict(movieId=[10,20,30,40,50,60,70,80,90],
        title=list("abcdefghi"),genres=["A","A|B","B",None,"C","A","B","A|B","(no genres listed)"]))
    t = pd.DataFrame([(1,10,5),(1,20,4),(1,30,2),(1,40,3),(1,50,2),
                      (2,60,5),(2,70,4),(2,80,3)],columns=["userId","movieId","rating"])
    pop = PopularityRecommender().fit(t,m)
    cf = CollaborativeFilteringRecommender(3,.01,.02,10,2).fit(t,m)
    content = ContentBasedRecommender().fit(t,m)
    hybrid = HybridRecommender().fit(t,m,cf,content)
    return t,m,dict(popularity=pop,collaborative=cf,content=content,hybrid=hybrid)


@pytest.fixture
def engine(sample):
    from src.recommendation.engine import RecommendationEngine
    e = RecommendationEngine.__new__(RecommendationEngine)
    e.models = sample[-1]
    e.pop = e.models["popularity"]
    e.selection = {"model":"collaborative"}
    return e


@pytest.fixture(scope="session")
def assistant():
    from src.conversation.conversation_manager import ConversationManager
    from src.utils.config import Settings
    return ConversationManager(settings=Settings())
