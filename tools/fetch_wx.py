"""Fetch latest METAR/TAF from aviationweather.gov Data API into wx/latest.json (run by GitHub Actions)."""
import json, sys, time, urllib.request, urllib.parse, datetime

ids = [l.strip().upper() for l in open('wx/stations.txt') if l.strip() and not l.startswith('#')]
BASE = 'https://aviationweather.gov/api/data/'
HDR = {'User-Agent': 'DA40-XC-Planner (github.com/topino-tbm/da40)'}

def get(kind, extra):
    q = urllib.parse.urlencode(dict({'ids': ','.join(ids), 'format': 'json'}, **extra))
    req = urllib.request.Request(f'{BASE}{kind}?{q}', headers=HDR)
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read().decode('utf-8')
    return json.loads(body) if body.strip() else []

out = {'fetched': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), 'source': 'aviationweather.gov Data API', 'metar': {}, 'taf': {}}
try:
    for m in get('metar', {'hours': '3'}):
        i, raw, t = m.get('icaoId'), m.get('rawOb'), m.get('obsTime') or 0
        if i and raw: out['metar'].setdefault(i, []).append([t, raw])
    for i in out['metar']: out['metar'][i] = [r for _, r in sorted(out['metar'][i], key=lambda x: -x[0])][:4]
    for t in get('taf', {}):
        i, raw = t.get('icaoId'), t.get('rawTAF')
        if i and raw and i not in out['taf']: out['taf'][i] = raw
except Exception as e:
    print('fetch failed:', e); sys.exit(1)
if not out['metar']: print('no METARs returned'); sys.exit(1)
json.dump(out, open('wx/latest.json', 'w'), indent=1)
print(f"{len(out['metar'])} METAR stations, {len(out['taf'])} TAFs")
