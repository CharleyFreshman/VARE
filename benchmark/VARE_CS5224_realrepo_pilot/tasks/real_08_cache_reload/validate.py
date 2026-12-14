
from pathlib import Path
import shutil, subprocess, tempfile, sys

HERE = Path(__file__).resolve().parent
def run(repo, hidden=False):
    env=dict(__import__("os").environ)
    env["PYTHONPATH"]=str(repo/"src")
    targets=[str(repo/"tests")]
    if hidden: targets.append(str(HERE/"hidden_tests"))
    return subprocess.run([sys.executable,"-m","pytest","-q",*targets],
                          cwd=repo,env=env,capture_output=True,text=True)

with tempfile.TemporaryDirectory() as tmp:
    repo=Path(tmp)/"repo"; shutil.copytree(HERE/"repo",repo)
    initial=run(repo, True)
    if initial.returncode == 0:
        raise SystemExit("INVALID: initial repository unexpectedly passes all tests")
    for src in (HERE/"solution").rglob("*"):
        if src.is_file():
            rel=src.relative_to(HERE/"solution"); dst=repo/rel
            dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,dst)
    solved=run(repo, True)
    print("INITIAL_RC",initial.returncode)
    print(initial.stdout[-1500:])
    print("SOLUTION_RC",solved.returncode)
    print(solved.stdout[-1500:])
    raise SystemExit(0 if solved.returncode == 0 else 2)
