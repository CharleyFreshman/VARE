from pathlib import Path
import csv,json

def publish(root,run_id,rows,summary,fail_stage=None):
    dest=Path(root)/run_id
    dest.mkdir(parents=True,exist_ok=True)
    with (dest/'stats.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['user_id','followers','followees']);w.writeheader();w.writerows(rows)
    if fail_stage=='after_stats':raise RuntimeError('injected')
    (dest/'summary.json').write_text(json.dumps(summary))
    if fail_stage=='after_summary':raise RuntimeError('injected')
    (dest/'manifest.json').write_text(json.dumps({'status':'complete','run_id':run_id}))
    return dest
