"""Build an allowlisted offline handoff and validate the archive."""
import hashlib
import json
import re
import shutil
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from src.evaluation.final_training import ROOT,OUT,REPORT,read,write,fingerprint,load_final,audit
from src.evaluation.final_evaluation import saved

SUB = ROOT/'submission'
BASE = SUB/'CineMind_AI'
ZIP = SUB/'CineMind_AI_Final_Submission.zip'
PRES = ROOT/'presentation'
DOC = ROOT/'docs'
FOLDERS = ['01_Source_Code','02_Dataset_Instructions','03_EDA_Notebooks','04_Model_Evaluation',
           '05_Project_Report','06_Presentation','07_Architecture_Diagrams','08_Screenshots',
           '09_Demo','10_Test_Results']


def require(ok,label):
    if not ok:
        raise ValueError(label)


def verify_archive(archive):
    with ZipFile(archive) as z:
        require(z.testzip() is None,'ZIP integrity')
        names = z.namelist()
        require(len(set(names))==len(names),'Duplicate path')
        for d in FOLDERS:
            require(any(n.startswith('CineMind_AI/'+d+'/') for n in names),d)
        for name in names:
            p = Path(name)
            require('..' not in p.parts and not p.is_absolute() and ':' not in name and len(name)<200,name)
            require(not set(p.parts).intersection({'.git','.env','.venv','__pycache__','raw','processed'}),name)
            require(p.suffix not in {'.pkl','.joblib','.pyc','.log','.tmp'},name)
            require(hashlib.sha256(z.read(name)).hexdigest()==fingerprint(SUB/name),name)
    print('ZIP verified',len(names),'files',archive.stat().st_size,'bytes')


def verify(bundle=True):
    import pymupdf
    import yaml
    from pptx import Presentation
    from PIL import Image
    audit()
    results,users,pred = saved()
    models = load_final()
    require(set(results.model)==set(models),'rankers')
    require(len(users)==562*4 and len(pred)==len(users)*10,'user rows')
    require(not pred.duplicated(['model','userId','movieId']).any(),'duplicates')
    for name,g in pred.groupby('model'):
        require(not any(i in models[name].seen[u] for u,i in zip(g.userId,g.movieId)),'history')
    require(read(OUT/'conversation_evaluation.json')['summary']['passed']>=18,'offline')
    for d,n in [(OUT/'figures',15),(OUT/'screenshots',12),(DOC/'diagrams',10)]:
        for j in range(1,n+1):
            image=next(d.glob(f'{j:02}_*.png'))
            with Image.open(image) as im:
                if d.name=='figures':
                    require(im.info['dpi'][0]>299,'resolution')
                im.verify()
    for path,count in [(OUT/'CineMind_AI_Project_Report.pdf',30),(PRES/'CineMind_AI_Final_Presentation.pdf',7),
                       (DOC/'Project_Overview.pdf',1),(DOC/'Project_Synopsis.pdf',2),(PRES/'Viva_Questions_and_Answers.pdf',6)]:
        with pymupdf.open(path) as doc:
            require(len(doc)==count and all(page.get_text().strip() for page in doc),path)
    deck=Presentation(PRES/'CineMind_AI_Final_Presentation.pptx')
    require(len(deck.slides)==7 and all(s.notes_slide.notes_text_frame.text for s in deck.slides),'notes')
    require('115 passed' in (OUT/'test_results.txt').read_text(encoding='utf8'),'tests')
    require((PRES/'CineMind_AI_Demo.mp4').stat().st_size>100000,'demo')
    services=yaml.safe_load((ROOT/'docker-compose.yml').read_text())['services']
    require(services['frontend']['environment']['BACKEND_URL']=='http://backend:8000','network')
    for s in services.values():
        require('USER cine' in (ROOT/s['build']['dockerfile']).read_text(),'user')
    if bundle and ZIP.exists():
        verify_archive(ZIP)
        require(fingerprint(ZIP)==read(SUB/'submission_manifest.json')['sha256'],'ZIP hash')
    print('Release evidence verified without scoring')


def package():
    verify(False)
    dest=[BASE/name for name in FOLDERS]
    entries={}
    def add(file,location):
        require(file.is_file() and not file.is_symlink(),file)
        if file.suffix in {'.txt','.md','.ipynb','.py','.json','.csv','.yml','.toml','.example'}:
            require(not re.search(rb'(?i)(?:[a-z]:[\\/]+users[\\/]|sk-[A-Za-z0-9_-]{25,}|ghp_[a-zA-Z0-9]{25,}|BEGIN [A-Z ]*PRIVATE KEY)',file.read_bytes()),file)
        location.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(file,location)
        entries[location.relative_to(SUB).as_posix()]=fingerprint(location)
    for name in ['pytest.ini','README.md','SECURITY.md','CHANGELOG.md','CONTRIBUTING.md','PROGRESS.md',
                 'requirements.txt','requirements-lock.txt','.gitignore','.gitattributes','.dockerignore',
                 '.env.example','Dockerfile.backend','Dockerfile.frontend','docker-compose.yml',
                 '.github/workflows/tests.yml','.streamlit/config.toml']:
        add(ROOT/name,dest[0]/name)
    for path in ROOT.glob('*.py'):
        add(path,dest[0]/path.name)
    for d in ('src','config','backend','frontend','tests','notebooks','reports','docs','presentation'):
        for path in (ROOT/d).rglob('*'):
            if not path.is_file() or path.suffix not in {'.py','.json','.md','.txt','.csv','.css','.ipynb','.png','.svg','.pdf','.docx','.pptx','.mp4'}:
                continue
            if any(part.startswith('.') for part in path.relative_to(ROOT).parts) or path.name=='test_results.txt' and path.parent!=OUT:
                continue
            if d=='reports' and path.parent!=OUT and OUT not in path.parents and path.suffix in {'.png','.svg'} and path.parent.name!='figures':
                continue
            add(path,dest[0]/path.relative_to(ROOT))
            if d=='notebooks':
                add(path,dest[2]/path.name)
            elif path.parent==DOC/'diagrams':
                add(path,dest[6]/path.name)
            elif path.parent==DOC and path.name.startswith(('Project_','Descriptions')):
                add(path,dest[4]/path.name)
            elif d=='presentation':
                add(path,dest[8 if 'demo' in path.name.lower() else 5]/path.name)
            elif path.parent==OUT/'screenshots':
                add(path,dest[7]/path.name)
            elif path.parent==OUT or path.parent==OUT/'figures':
                idx=4 if path.name.startswith('CineMind') else 9 if path.name.startswith(('test_results.txt','conversation','performance','security','FINAL','RELEASE')) else 3
                add(path,dest[idx]/path.relative_to(OUT))
    add(DOC/'DATASET.md',dest[1]/'DATASET.md')
    notice = DOC/'MovieLens_README.txt'
    archive = ROOT/'data/raw/ml-latest-small.zip'
    if archive.exists():
        with ZipFile(archive) as original:
            notice.write_bytes(original.read('ml-latest-small/README.txt'))
    add(notice,dest[1]/notice.name)
    add(notice,dest[0]/'docs'/notice.name)
    add(DOC/'README_FIRST.md',BASE/'README_FIRST.md')
    add(OUT/'reproducibility.md',dest[9]/'reproducibility.md')
    tmp=ZIP.with_suffix('.tmp')
    with ZipFile(tmp,'w',compression=ZIP_DEFLATED,compresslevel=5) as z:
        for name in sorted(entries):
            z.write(SUB/name,name)
    verify_archive(tmp)
    tmp.replace(ZIP)
    entries[ZIP.name]=fingerprint(ZIP)
    write(SUB/'submission_manifest.json',dict(sha256=entries[ZIP.name],files=entries))
    (SUB/'SHA256SUMS.txt').write_text(''.join(f'{v}  {k}\n' for k,v in sorted(entries.items())))

