import os, shutil, subprocess, sys, re
from pathlib import Path

ROOT = Path(r"d:\TraeCN\Garth\VARE\benchmark\tasks")
TMP = Path(r"d:\TraeCN\Garth\VARE\.tmp")
IGN = shutil.ignore_patterns("__pycache__", ".pytest_cache")


def fresh(src, dst):
    if dst.exists():
        shutil.rmtree(dst, ignore_errors=True)
    shutil.copytree(src, dst, ignore=IGN)


def run(cwd, py_path):
    env = dict(os.environ)
    env["PYTHONPATH"] = str(py_path)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    p = subprocess.run([sys.executable, "-m", "pytest", "-q", "--no-header", "-p", "no:cacheprovider", "."],
                       cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
    out = p.stdout + p.stderr
    m = re.search(r"(\d+) failed", out)
    failed = int(m.group(1)) if m else 0
    m = re.search(r"(\d+) passed", out)
    passed = int(m.group(1)) if m else 0
    return p.returncode, failed, passed


summary = []
for n in range(45, 51):
    tid = "task_%03d" % n
    src = ROOT / tid
    work = TMP / ("dsa_%03d" % n)
    hid = TMP / ("dsa_%03d_h" % n)
    for d in (work, hid):
        if d.exists():
            shutil.rmtree(d, ignore_errors=True)

    fresh(src / "repo", work)
    rc1, f1, p1 = run(work, work)

    for f in (src / "solution").glob("*"):
        if f.is_file():
            shutil.copy2(f, work / f.name)
    rc2, f2, p2 = run(work, work)

    fresh(src / "hidden_tests", hid)
    rc3, f3, p3 = run(hid, work)

    fresh(src / "repo", work)
    rc4, f4, p4 = run(hid, work)

    line = "%s init_pub: failed=%d passed=%d rc=%d | sol_pub: failed=%d passed=%d rc=%d | hidden_on_sol: failed=%d passed=%d rc=%d | hidden_on_init: failed=%d passed=%d rc=%d" % (
        tid, f1, p1, rc1, f2, p2, rc2, f3, p3, rc3, f4, p4, rc4)
    print(line)
    print("   quad:", f1, p2, p3, f4)
    summary.append((tid, f1, p2, p3, f4, rc2, rc3))

for d in TMP.glob("dsa_0*"):
    shutil.rmtree(d, ignore_errors=True)
print("ALL OK" if all(s[1] > 0 and s[5] == 0 and s[6] == 0 and s[4] > 0 for s in summary) else "CHECK FAILURES")
print(summary)
