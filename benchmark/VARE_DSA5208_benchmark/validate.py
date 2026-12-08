import json, subprocess, sys, tempfile, shutil
from pathlib import Path
root=Path(__file__).resolve().parent
ids=[x['id'] for x in json.loads((root/'manifest.json').read_text())['tasks']]
for tid in ids:
    t=root/'tasks'/tid
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp);shutil.copytree(t/'repo',p/'repo');shutil.copy2(t/'hidden_tests'/'test_hidden.py',p/'repo'/'test_hidden.py')
        def run():
            return subprocess.run([sys.executable,'-m','pytest','-q','-p','no:cacheprovider','--rootdir='+str(p/'repo'),'.'],cwd=p/'repo',capture_output=True,text=True).returncode
        before=run();shutil.copy2(t/'solution'/'task_impl.py',p/'repo'/'task_impl.py');after=run()
        assert before!=0 and after==0,(tid,before,after)
        print(tid,'initial FAIL, solution PASS')
print('ALL VERIFIED:',len(ids))
