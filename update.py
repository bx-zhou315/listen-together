"""Refresh the post-snapshot Mandarin catalogue. Don't truncate it to API page one."""
import json
from datetime import date
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

SNAPSHOT = '2026-11-01'
URL = 'https://api.st-helens.org.uk/v1.0/talks?size=50&page={}&recommended=false&lang=4&sortby=date&direction=desc&buckets=0'
OUT = Path(__file__).with_name('latest.json')

def fetch(page):
    req = Request(URL.format(page), headers={'User-Agent':'Mozilla/5.0 (family sermon page updater)', 'Accept':'application/json'})
    with urlopen(req, timeout=60) as r:
        return json.load(r)

def collect(read=fetch):
    rows, seen, page, total = [], set(), 1, None
    while True:
        data = read(page)
        entries = data['talkslist']
        if total is None:
            total = int(data['total'])
        if (not entries or int(data['query']['page']) != page or int(data['total']) != total):
            raise ValueError('Incomplete or shifting catalogue. Previous feed retained.')
        dates = []
        for entry in entries:
            t = entry['talk']
            uid, day = int(t['id']), date.fromisoformat(t['date'][:10]).isoformat()
            if uid in seen:
                raise ValueError('Duplicate talk. Retry on the next run.')
            seen.add(uid)
            dates.append(day)
            series = t.get('series') or {}
            if day <= SNAPSHOT or t.get('restricted',True) or series.get('restricted') or str(t['language'])!='4':
                continue
            mp3 = next((d for d in t.get('downloads') or [] if urlparse(d.get('location') or '').path.lower().endswith('.mp3')),None)
            if not mp3:
                continue
            handout = (t.get('handouts') or [{}])[0].get('location') or ''
            ref = '; '.join(b.get('bible_ref') or '' for b in t.get('bible_refs') or [])
            rows.append([uid,day,(t.get('title') or ref or day).strip(),ref,
                ', '.join(s.get('name') or '' for s in t.get('speaker') or []),
                (series.get('name') or '').strip(),series.get('id'),(t.get('type') or {}).get('name') or 'SC',
                urlparse(mp3['location']).path.rsplit('/',1)[-1],int(mp3.get('duration') or 0),
                handout.split('/handout-download/')[-1] if '/handout-download/' in handout else ''])
        if min(dates)<=SNAPSHOT or len(seen)>=total:
            break
        page += 1
        if page>100:
            raise ValueError('Check API pagination.')
    return sorted(rows,key=lambda r:r[1],reverse=True)

if __name__=='__main__':
    rows = collect()
    old = json.loads(OUT.read_text(encoding='utf8')) if OUT.exists() else []
    if not rows and old:
        raise ValueError('Empty response. Review source and withdrawals before clearing the feed.')
    print('Public MP3s since snapshot:',len(rows),'latest:', rows[0][1] if rows else 'none')
    if rows!=old:
        tmp=OUT.with_suffix('.tmp')
        tmp.write_text(json.dumps(rows,ensure_ascii=False,indent=0),encoding='utf8')
        tmp.replace(OUT)
    else:
        print('no change')
