"""Start a local worker pair and stop only children owned by this launcher."""
import argparse
import os
import signal
import socket
import subprocess
import sys
import time
from contextlib import contextmanager
import requests
from backend.config import Config,ROOT


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        return sock.getsockname()[1]


def check(config,backend=True,frontend=True):
    if backend and (ROOT/"artifacts/final/model_manifest.json").exists():
        from src.evaluation.final_training import check as check_frozen,PATHS
        check_frozen()
        if not all(p.exists() for p in PATHS.values()):
            raise FileNotFoundError("Missing final refit")
    elif backend:
        from src.utils.model_utils import identity,read,OUT
        key = identity()
        meta = read(OUT/"best_model.json")
        if any(meta[k]!=v for k,v in key.items()):
            raise ValueError("Mismatched dataset or configuration")
        for name in ["popularity_model.pkl","collaborative/model.joblib","content_based/model.joblib","hybrid/model.joblib"]:
            if not (ROOT/"artifacts"/name).is_file():
                raise FileNotFoundError(name)
    if frontend and not (ROOT/"frontend/app.py").exists():
        raise FileNotFoundError("frontend/app.py")
    ports = []
    if backend:
        ports.append((config.api_host,config.api_port))
    if frontend:
        ports.append(("127.0.0.1",config.streamlit_server_port))
    if len(set(ports))!=len(ports):
        raise ValueError("Use different API and frontend ports")
    for host,port in ports:
        with socket.socket() as sock:
            try:
                if os.name=="nt":
                    sock.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
                else:
                    sock.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
                sock.bind((host,port))
            except OSError:
                raise RuntimeError(f"Cannot bind {host}:{port}. Choose another port or stop your own server.") from None


def ready(child,url,api=False):
    until = time.monotonic()+180
    while time.monotonic()<until:
        if child.poll() is not None:
            raise RuntimeError("Child exited during startup")
        try:
            r = requests.get(url,timeout=2)
            if r.ok and (not api or r.json()["status"]=="ready"):
                return
            if r.status_code==503:
                raise RuntimeError("Service unavailable. Verify model artifacts and configuration.")
        except requests.RequestException:
            pass
        time.sleep(.3)
    raise RuntimeError("Startup timed out")


@contextmanager
def servers(config,backend=True,frontend=True,offline=False):
    check(config,backend,frontend)
    env = dict(os.environ,API_PORT=str(config.api_port),BACKEND_URL=config.api_url,
               STREAMLIT_SERVER_PORT=str(config.streamlit_server_port),PYTHONUTF8="1")
    if offline:
        env["LLM_PROVIDER"]="rule_based"
    children = []
    def launch(*args):
        proc = subprocess.Popen([sys.executable,"-m",*args],cwd=ROOT,env=env,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name=="nt" else 0,
            start_new_session=os.name!="nt")
        children.append(proc)
        return proc
    try:
        if backend:
            worker = launch("uvicorn","backend.main:app","--host",config.api_host,"--port",
                str(config.api_port),"--workers","1","--no-access-log","--log-level",config.log_level.lower())
            ready(worker,config.api_url+"/health",True)
            print("API",config.api_url,"Docs",config.api_url+"/docs","Health",config.api_url+"/health",flush=True)
        if frontend:
            ui = launch("streamlit","run","frontend/app.py","--server.address=127.0.0.1",
                 "--server.port="+str(config.streamlit_server_port),"--server.headless=true",
                 "--browser.gatherUsageStats=false")
            url = "http://127.0.0.1:"+str(config.streamlit_server_port)
            ready(ui,url+"/_stcore/health")
            print("Frontend",url,flush=True)
        yield children
    finally:
        for child in reversed(children):
            if child.poll() is None:
                try:
                    child.send_signal(signal.CTRL_BREAK_EVENT if os.name=="nt" else signal.SIGINT)
                    child.wait(timeout=6)
                except (OSError,subprocess.TimeoutExpired):
                    child.terminate()
                    try:
                        child.wait(timeout=4)
                    except subprocess.TimeoutExpired:
                        child.kill()
                        child.wait()


def test_config():
    port = free_port()
    ui = free_port()
    while ui==port:
        ui = free_port()
    return Config(api_host="127.0.0.1",api_port=port,backend_url=f"http://127.0.0.1:{port}",
                  streamlit_server_port=ui)


def main():
    parser = argparse.ArgumentParser()
    flags = parser.add_mutually_exclusive_group()
    for key in ("check","backend-only","frontend-only"):
        flags.add_argument("--"+key,action="store_true")
    args = parser.parse_args()
    cfg = Config()
    if args.check:
        check(cfg)
        print("Configuration, files, fingerprints and ports OK")
        return
    if os.name=="nt":
        signal.signal(signal.SIGBREAK,signal.default_int_handler)
    signal.signal(signal.SIGTERM,signal.default_int_handler)
    with servers(cfg,not args.frontend_only,not args.backend_only) as children:
        while all(p.poll() is None for p in children):
            time.sleep(.5)
        raise RuntimeError("A server stopped unexpectedly")


if __name__=="__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("CineMind stopped.")
    except (OSError,RuntimeError,ValueError) as exc:
        raise SystemExit(str(exc))
