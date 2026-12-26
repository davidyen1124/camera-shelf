"""Reference photos for looking at only (research/, git-ignored), one polite request at a time:
python3 blender/refs.py "<folder>|<commons search>|<n>" ..."""
import json, os, sys, time, urllib.request, urllib.parse, urllib.error, re
R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'research')
def get(u):
    for k in range(4):
        time.sleep(1.5)
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'ref-fetch/1.0'}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(min(90, int(e.headers.get('Retry-After') or 20)))
    raise RuntimeError('still limited')
for a in sys.argv[1:]:
    f, q, n = (a.split('|') + ['8'])[:3]; os.makedirs(f'{R}/{f}', exist_ok=True)
    try: P = json.loads(get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(dict(action='query', generator='search', gsrsearch=q + ' filetype:bitmap', gsrnamespace=6, gsrlimit=n, prop='imageinfo', iiprop='url|size|mime', iiurlwidth=1280, format='json')))).get('query', {}).get('pages', {})
    except Exception as e: print(f, q, 'FAILED', e, flush=True); continue
    print(f, q, len(P), flush=True)
    for p in P.values():
        i = p['imageinfo'][0]; o = f"{R}/{f}/" + (re.sub(r'[^A-Za-z0-9]+', '_', p['title'][5:-4])[:70] or 'x') + '.jpg'
        if os.path.exists(o) or i['mime'] != 'image/jpeg': continue
        try: open(o, 'wb').write(get(i.get('thumburl') or i['url'])); print('  ', os.path.basename(o), flush=True)
        except Exception as e: print('  fail', e, flush=True)
