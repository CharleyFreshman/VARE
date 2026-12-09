from pathlib import Path
import csv,json,os,tempfile,shutil

def publish(root,run_id,rows,summary,fail_stage=None):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    if not run_id or run_id in ('.','..') or '/' in run_id or '\\' in run_id:raise ValueError('invalid run id')
    dest=root/run_id
    if dest.exists():raise FileExistsError(run_id)
    temp=Path(tempfile.mkdtemp(prefix='.pending-',dir=root))
    try:
        with (temp/'stats.csv').open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=['user_id','followers','followees']);w.writeheader();w.writerows(rows)
        if fail_stage=='after_stats':raise RuntimeError('injected')
        (temp/'summary.json').write_text(json.dumps(summary,sort_keys=True),encoding='utf-8')
        if fail_stage=='after_summary':raise RuntimeError('injected')
        (temp/'manifest.json').write_text(json.dumps({'status':'complete','run_id':run_id},sort_keys=True),encoding='utf-8')
        if dest.exists():raise FileExistsError(run_id)
        temp.rename(dest)
        return dest
    finally:
        if temp.exists():shutil.rmtree(temp)
