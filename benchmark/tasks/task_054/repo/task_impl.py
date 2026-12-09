import csv
from pathlib import Path

def load_stats(data_dir):
    stats={}
    for path in sorted(Path(data_dir).glob('part-*.csv')):
        with path.open(newline='') as f:
            for row in csv.DictReader(f):
                stats[row['user_id']]={'followers':int(row['followers']),'followees':int(row['followees'])}
    return stats

def get_user(stats,user_id):
    return {'user_id':user_id,**stats[user_id]}
