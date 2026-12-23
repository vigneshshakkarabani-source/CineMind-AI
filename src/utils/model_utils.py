"""Paths, input identity and atomic experiment checkpoints."""
from pathlib import Path
import hashlib
import json
import joblib
import pandas as pd
from src.loading import ROOT

DATA = ROOT/"data/processed"
ART = ROOT/"artifacts"
REPORT = ROOT/"reports"
OUT = REPORT/"models"
VERSION = "3.0"
DIRECTIONS = {"content":"content_based","collaborative":"collaborative","hybrid":"hybrid"}


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def write(path,obj):
    path.write_text(json.dumps(obj,indent=2,allow_nan=False),encoding="utf8")


def fingerprint(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def identity():
    return dict(training_fingerprint=fingerprint(DATA/"train.csv"),
                validation_fingerprint=fingerprint(DATA/"validation.csv"),
                catalog_version=fingerprint(DATA/"movies_processed.csv"),model_version=VERSION)


def load_inputs():
    return tuple(pd.read_csv(DATA/(key+".csv")) for key in ["train","validation","movies_processed"])


def save_checked(model,path,identity):
    model.identity = identity
    tmp = path.with_suffix(".tmp")
    model.save_model(tmp)
    tmp.replace(path)


def load_checked(path,identity):
    model = joblib.load(path)
    if model.identity!=identity:
        raise ValueError("Stale model or catalog. Run python run_phase3.py")
    return model
