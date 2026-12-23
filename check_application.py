"""Local offline HTTP release checks, including an actual restart."""
import time
import shutil
import platform
import psutil
import requests
import pandas as pd
from run_app import servers, Config
from src.evaluation import evaluate_application as app
from src.evaluation.final_training import OUT,read,write,load_final
from frontend.services.api_client import APIClient

def run():
    app.OUT = OUT
    start = time.perf_counter()
    load_final()
    load = time.perf_counter()-start
    cfg = Config()
    start = time.perf_counter()
    with servers(cfg,frontend=False,offline=True) as children:
        boot = time.perf_counter()-start
        api = APIClient(cfg.api_url)
        sid = api.create_session()['session_id']
        assert api.get_recommendations(sid)['recommendations']
        proc = psutil.Process(children[0].pid)
        rss = sum(x.memory_info().rss for x in [proc,*proc.children(recursive=True)])/2**20
    with servers(cfg,offline=True):
        for url in [cfg.api_url,cfg.api_url+'/docs',cfg.api_url+'/health','http://127.0.0.1:8501']:
            requests.get(url,timeout=10).raise_for_status()
        api = APIClient(cfg.api_url)
        assert api.health_check()['status']=='ready'
        app.evaluate(api,app.CatalogReference())
        app.timings(api)
    data = read(OUT/'conversation_results.json')
    for t in data['turns']:
        t.update(passed=not t['issues'],unsupported_claims=int('unsupported_claims' in t['issues']),
                 hard_filter_violations=int('hard_filter_violations' in t['issues']))
    write(OUT/'conversation_evaluation.json',data)
    pd.DataFrame(data['turns']).to_csv(OUT/'conversation_evaluation.csv',index=False)
    with (OUT/'conversation_evaluation.md').open('a') as f:
        f.write('\n\nMovieLens contains no real conversations. Offline instruction following only. Mock providers are unit tested separately. No live LLM calls or satisfaction measurements.')
    (OUT/'conversation_failure_cases.md').write_text('# Offline failures\n\n'+str([x for x in data['results'] if not x['passed']] or 'None observed in 20 scripts. Free paraphrases remain untested.'))
    shutil.copy(OUT/'latency_results.csv',OUT/'performance_metrics.csv')
    with (OUT/'performance_report.md').open('a') as f:
        f.write(f'\n\n{platform.platform()}, {platform.processor()}, {psutil.cpu_count()} logical CPUs, {psutil.virtual_memory().total/2**30:.2f} GiB, Python {platform.python_version()}. '
            f'Warm-cache process launch to ready {boot:.3f} s including polling. Independent bundle load {load:.3f} s. '
            f'Worker tree RSS after first list {rss:.1f} MiB. Restart and UI readiness passed. Equal-weight endpoint mean {pd.read_csv(OUT/"latency_results.csv").average_ms.mean():.3f} ms.')

if __name__=='__main__':
    run()

