import csv
from pathlib import Path

def load_stats(data_dir):
    stats={}
    for path in sorted(Path(data_dir).glob('part-*.csv')):
        with path.open(newline='',encoding='utf-8') as f:
            reader=csv.DictReader(f)
            if not reader.fieldnames or not {'user_id','followers','followees'}.issubset(reader.fieldnames):raise ValueError('missing required columns')
            for row in reader:
                uid=row['user_id']
                if not uid or not uid.isascii() or not uid.isdecimal():raise ValueError('invalid user id')
                try:
                    a=int(row['followers']);b=int(row['followees'])
                except (TypeError,ValueError):raise ValueError('invalid counts')
                if a<0 or b<0:raise ValueError('negative counts')
                value={'followers':a,'followees':b}
                if uid in stats and stats[uid]!=value:raise ValueError('conflicting duplicate user id')
                stats[uid]=value
    if not stats:raise ValueError('no stats rows')
    return stats

def get_user(stats,user_id):
    return {'user_id':user_id,**stats[user_id]}
