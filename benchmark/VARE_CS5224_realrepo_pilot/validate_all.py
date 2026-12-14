from pathlib import Path
import subprocess,sys,json
ROOT=Path(__file__).resolve().parent
results=[]
for task in sorted((ROOT/"tasks").iterdir()):
    if not task.is_dir(): continue
    try:
        p=subprocess.run([sys.executable,str(task/"validate.py")],capture_output=True,text=True,timeout=30)
        results.append({"task":task.name,"returncode":p.returncode,"output":(p.stdout+p.stderr)[-1000:]})
    except subprocess.TimeoutExpired:
        results.append({"task":task.name,"returncode":124,"output":"TIMEOUT"})
print(json.dumps(results,ensure_ascii=False,indent=2))
sys.exit(0 if all(x["returncode"]==0 for x in results) else 1)
