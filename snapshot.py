"""Validate and append one weekly observation to the tracked source file."""
import json, sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

FILE = Path(__file__).parent / 'public' / 'data.json'
FIELDS = ('id','company','title','city','region','family','evidence','url')
REGIONS = {'Twin Cities', 'Greater Minnesota'}

def validate(s):
    if not isinstance(s,dict) or date.fromisoformat(s['week']).weekday() != 0:
        raise ValueError('Snapshot week must be an ISO Monday')
    if not isinstance(s['coverage'],str) or not s['coverage'].strip():
        raise ValueError('Provide a coverage note')
    seen = set()
    if not isinstance(s['roles'],list):
        raise ValueError('roles must be a list')
    for r in s['roles']:
        if not all(isinstance(r[k],str) and r[k].strip() for k in FIELDS):
            raise ValueError('Role fields must be nonempty text')
        if r['region'] not in REGIONS:
            raise ValueError('Unknown Minnesota region: '+r['region'])
        u = urlsplit(r['url'])
        if u.scheme != 'https' or not u.hostname or u.username:
            raise ValueError('Use an HTTPS employer source URL')
        if r['id'] in seen:
            raise ValueError('Duplicate requisition: '+r['id'])
        seen.add(r['id'])
        if not all(isinstance(r[k],list) and r[k] and all(isinstance(t,str) and t.strip() for t in r[k]) for k in ('themes','skills')):
            raise ValueError('Provide themes and skills')
    return s

def main():
    s = validate(json.loads(Path(sys.argv[1]).read_text()))
    data = json.loads(FILE.read_text())
    # A second pass in the same week improves the baseline; it is not another trend point.
    by_week = {x['week']: x for x in data['snapshots']}
    by_week[s['week']] = s
    data['snapshots'] = [by_week[k] for k in sorted(by_week)]
    temp = FILE.with_suffix('.tmp')
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    temp.replace(FILE)
    print(f"Saved {s['week']}: {len(s['roles'])} postings")

if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, IndexError) as e:
        raise SystemExit(f'Cannot save snapshot: {e}')
