import pandas as pd
from src.evaluation.evaluate_models import Validation
from src.evaluation.evaluate_baseline import evaluate_model


def test_protocol(sample):
    train,m,models = sample
    val = pd.DataFrame(dict(userId=[1,2],movieId=[90,10],rating=[5,5]))
    bench = Validation(train,val,models["popularity"])
    for model in models.values():
        assert model.ids[model.candidates(1)].tolist()==[60,70,80,90]
        assert model.votes[model.index[90]]==0
        stats,users = bench.evaluate(model,True)
        assert users.userId.tolist()==[1]
        expected,_ = evaluate_model(model,train,val,len(m))
        for name,value in bench.evaluate(model).items():
            assert value==expected[name]==stats[name]


def test_inputs_are_only_train_validation_catalog(monkeypatch):
    from src.utils.model_utils import load_inputs
    monkeypatch.setattr(pd,"read_csv",lambda path:path.stem)
    assert load_inputs()==("train","validation","movies_processed")
