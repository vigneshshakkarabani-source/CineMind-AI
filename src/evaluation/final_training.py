"""Immutable experiment inputs and standalone refits. Run from repository root."""
import hashlib
import platform
from datetime import datetime, timezone
from importlib.metadata import version
import joblib
import pandas as pd
from src.loading import ROOT, load_tables
from src.data_split import chronological_split
from src.feature_engineering import training_stats
from src.utils.model_utils import (ART, REPORT, DATA, DIRECTIONS, fingerprint, read,
                                  identity, load_inputs, write)
from src.models.popularity import PopularityRecommender
from src.models.content_based import ContentBasedRecommender
from src.models.collaborative import CollaborativeFilteringRecommender
from src.models.hybrid import HybridRecommender

OUT = REPORT/'final'
STORE = ART/'final'
CONFIG = ROOT/'config/final_model_config.json'
PROTOCOL = ROOT/'config/final_evaluation_protocol.json'
PATHS = {k: STORE/v/'model.joblib' for k,v in {'popularity':'popularity',**DIRECTIONS}.items()}


def now():
    return datetime.now(timezone.utc).isoformat()


def audit():
    OUT.mkdir(exist_ok=True)
    tables = load_tables()
    raw = tables['ratings']
    counts = [raw.userId.nunique(),len(tables['movies']),raw.movieId.nunique(),len(raw),
              len(tables['tags']),len(tables['links'])]
    if counts != [610,9742,9724,100836,3683,9742]:
        raise ValueError(counts)
    for name,part in zip(['train','validation','test'],chronological_split(raw)):
        actual = pd.read_csv(DATA/(name+'.csv'))[raw.columns]
        pd.testing.assert_frame_equal(part,actual)
        print(name,len(actual))
    if any(read(ROOT/'config/model_config.json')['selection'][k]!=v for k,v in identity().items()):
        raise ValueError('Phase 3 fingerprint mismatch')
    (OUT/'data_integrity_report.md').write_text(
        '# Integrity\n\nUsers, movies, rated movies, ratings, tags and links respectively '
        +str(counts)+'. Exact raw event equality, unique pairs, intact time groups and strict ordering passed.\n\n'
        +(REPORT/'data_split_report.md').read_text(encoding='utf8')+
        '\nThe original reservation ended at final scoring. Refit uses 91,061 rows, 58 below plan.',encoding='utf8')


def code():
    files = [*sorted((ROOT/'src/models').glob('*.py')),
             *(ROOT/'src/evaluation'/f for f in ('metrics.py','final_training.py','final_evaluation.py'))]
    return {p.name:hashlib.sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest() for p in files}


def digest():
    return hashlib.sha256(CONFIG.read_bytes()+PROTOCOL.read_bytes()).hexdigest()


def check():
    p = read(PROTOCOL)
    if (p['identity']!=identity() or p['code']!=code() or p['config']!=fingerprint(CONFIG)
            or digest() not in (OUT/'frozen_configuration.md').read_text()):
        raise ValueError('Frozen inputs changed')


def freeze():
    audit()
    if CONFIG.exists() or PROTOCOL.exists():
        check()
        return
    config = read(ROOT/'config/model_config.json')
    config['scores'] = pd.read_csv(REPORT/'model_comparison.csv').set_index('model').ndcg_at_10.to_dict()
    config['models']['collaborative']['maximum_epochs'] = config['models']['collaborative']['best_epoch']
    config['fallback'] = 'Popularity without usable history or seeds, genre cosine with explicit preferences'
    write(CONFIG,config)
    write(PROTOCOL,dict(frozen=now(),identity=identity(),code=code(),config=fingerprint(CONFIG),
        python=platform.python_version(),versions={x:version(x) for x in
        ['pandas','numpy','scikit-learn','scipy','joblib','matplotlib','pytest']},
        test_sha256=fingerprint(DATA/'test.csv'),fit='train + validation',split='test',
        candidates='all catalog minus combined history, score descending then movieId ascending',
        relevance='binary rating >= 4',minimum_history=5,min_positive=1,k=10,
        metrics='macro precision recall ndcg, union / catalog, timed recommend, joblib bytes',
        groups='history <50, 50-149, >=150',bootstrap='paired users 5000 draws seed 42'))
    (OUT/'frozen_configuration.md').write_text('# Validation selection\n\nSHA256 '+digest()+
        '\n\nUTC '+read(PROTOCOL)['frozen']+'\n\nValidation NDCG@10 '+str(config['scores'])+
        '\n\nPopularity wins. Eight factor trials and five weights reviewed. '
        '50 factors, step 0.005, L2 0.05, epoch 5, batch 128, seed 42. Hybrid CF weight 1. '
        'Binary genre cosine and positive counts use 4 stars. See both final JSON files in config.')


def load_final():
    check()
    manifest = read(STORE/'model_manifest.json')
    if manifest['freeze']!=digest() or any(manifest['files'][k]!=fingerprint(v) for k,v in PATHS.items()):
        raise ValueError('Artifact mismatch')
    return {k:joblib.load(v) for k,v in PATHS.items()}


def train():
    check()
    if (STORE/'model_manifest.json').exists():
        load_final()
        print('Verified saved refit')
        return
    train,val,movies = load_inputs()
    history = pd.concat([train,val],ignore_index=True)
    cfg = read(CONFIG)['models']
    params = dict(cfg['collaborative'])
    params.pop('best_epoch')
    cf = CollaborativeFilteringRecommender(**params).fit(history,movies)
    content = ContentBasedRecommender().fit(history,movies)
    models = dict(popularity=PopularityRecommender().fit(history,movies),content=content,
                  collaborative=cf,hybrid=HybridRecommender(cfg['hybrid']['alpha']).fit(history,movies,cf,content))
    for key,path in PATHS.items():
        path.parent.mkdir(parents=True,exist_ok=True)
        joblib.dump(models[key],path)
    for name,frame in zip(['movies','users'],training_stats(history,movies)):
        frame.to_csv(STORE/(name+'.csv'),index=False)
    write(STORE/'catalog_manifest.json',dict(movies=len(movies),ratings=len(history),**identity()))
    write(STORE/'model_versions.json',dict(version='1.0.0',created=now(),versions=read(PROTOCOL)['versions']))
    write(STORE/'model_manifest.json',dict(freeze=digest(),files={k:fingerprint(v) for k,v in PATHS.items()}))
    print('Refitted',len(history),cf.best_epoch)

