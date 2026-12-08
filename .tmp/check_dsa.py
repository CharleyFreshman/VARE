import json, shutil, subprocess, sys, tempfile
from pathlib import Path

root = Path(sys.argv[1])
rows = []
for d in sorted((root / "tasks").iterdir()):
    if not (d / "task.json").exists():
        continue
    tid = d.name
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "repo"
        shutil.copytree(d / "repo", work, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
        hid = Path(tmp) / "hidden"
        shutil.copytree(d / "hidden_tests", hid, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))

        def run(cwd, target):
            import os
            env = dict(os.environ)
            env["PYTHONPATH"] = str(work)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            p = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider", target],
                               cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
            return p.returncode

        init_pub = run(work, ".")
        init_hid = run(hid, ".")
        for f in (d / "solution").glob("*"):
            if f.is_file():
                shutil.copy2(f, work / f.name)
        sol_pub = run(work, ".")
        sol_hid = run(hid, ".")
        rows.append((tid, init_pub, init_hid, sol_pub, sol_hid))
        print(tid, "init_pub=", init_pub, "init_hid=", init_hid, "sol_pub=", sol_pub, "sol_hid=", sol_hid)
bad = [r for r in rows if r[3] != 0 or r[4] != 0 or r[1] == 0]
print("issues:", bad)
