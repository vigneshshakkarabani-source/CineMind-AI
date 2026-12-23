import numpy as np
import pandas as pd
import pytest
from src.utils.model_utils import save_checked,load_checked


def test_round_trip(sample,tmp_path):
    for key,model in sample[-1].items():
        path = tmp_path/key
        model.save_model(path)
        loaded = type(model).load_model(path)
        np.testing.assert_allclose(model.score_candidates(1),loaded.score_candidates(1))
        pd.testing.assert_frame_equal(model.recommend(1),loaded.recommend(1))
        if key!="popularity":
            save_checked(model,path,{"catalog":"abc","version":1})
            with pytest.raises(ValueError):
                load_checked(path,{"catalog":"def","version":1})
