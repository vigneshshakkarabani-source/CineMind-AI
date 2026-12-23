"""Exercise the packaged source using a temporary project and the official cached ZIP."""
from pathlib import Path
from zipfile import ZipFile
from tempfile import TemporaryDirectory
import shutil,os,subprocess,sys
from run_app import test_config
from src.loading import RAW
from release import ZIP

with TemporaryDirectory() as tmp:
    with ZipFile(ZIP) as z:
        for item in z.namelist():
            if item.startswith('CineMind_AI/01_Source_Code/'):
                z.extract(item,tmp)
    root = Path(tmp)/'CineMind_AI/01_Source_Code'
    (root/'data/raw').mkdir(parents=True)
    shutil.copy(RAW/'ml-latest-small.zip',root/'data/raw')
    env=dict(os.environ,LLM_PROVIDER='rule_based',PYTHONUTF8='1')
    def run(*args):
        subprocess.run([sys.executable,*args],cwd=root,env=env,check=True)
    run('-m','src.audit')
    run('prepare_release.py')
    run('run_phase6.py','--verify')
    run('-m','pytest','-q','--tb=short')
    run('-c',"""from run_app import servers,test_config
from frontend.services.api_client import APIClient
c=test_config()
with servers(c,offline=True):
    a=APIClient(c.api_url)
    s=a.create_session()['session_id']
    a.send_chat_message(s,'I liked Shutter Island.')
    r=a.send_chat_message(s,'Skip horror.')
    assert a.get_session(s)['active_preferences']['liked_movie_ids']==[74458]
    i=r['recommendations'][0]['movieId']
    assert i not in a.submit_feedback(s,i,'seen')['last_recommendation_ids']
    print('Packaged offline application passed')""")

