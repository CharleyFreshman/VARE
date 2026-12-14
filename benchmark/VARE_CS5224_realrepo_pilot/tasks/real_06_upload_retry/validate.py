
from pathlib import Path
import shutil, subprocess, tempfile, sys, os
HERE=Path(__file__).resolve().parent
def run(repo, hidden):
    env=dict(os.environ); env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"]="1"
    env["PYTHONPATH"]=str(repo/"src")
    paths=[str(repo/"tests")]
    if hidden: paths.append(str(HERE/"hidden_tests"))
    return subprocess.run([sys.executable,"-m","pytest","-q","-p","no:cacheprovider",*paths],
        cwd=repo,env=env,capture_output=True,text=True,timeout=12)
with tempfile.TemporaryDirectory() as tmp:
    repo=Path(tmp)/"repo";shutil.copytree(HERE/"repo",repo)
    initial=run(repo,True)
    if initial.returncode==0: raise SystemExit("INVALID: initial passes")
    for src in (HERE/"solution").rglob("*"):
        if src.is_file():
            rel=src.relative_to(HERE/"solution");dst=repo/rel
            dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
    solved=run(repo,True)
    print("initial_rc",initial.returncode)
    print("solution_rc",solved.returncode)
    print((solved.stdout+solved.stderr)[-1200:])
    raise SystemExit(0 if solved.returncode==0 else 2)
