from urllib.request import urlopen
import json,re,html,time
from pathlib import Path
def page(path):
    with urlopen('https://pluto.tv'+path,timeout=22) as r:
        if not r.url.startswith('https://pluto.tv/gsa/'):raise ValueError('GSA '+path)
        return r.read().decode()
def walk(x):
    if isinstance(x,dict):
        yield x
        for v in x.values():yield from walk(v)
    if isinstance(x,list):
        for v in x:yield from walk(v)
def objects(s):
    for js in re.findall(r'<script[^>]+type="application/json"[^>]*>(.*?)</script>',s,re.S):
        yield from walk(json.loads(js))
for path in ['/gsa/movies/','/gsa/shows/','/gsa/watch/live-tv/']:
    s=page(path)
    a=re.findall(r'<a [^>]*href="/gsa/(?:movies|shows|watch/live-tv)/[0-9a-f]{24}[^"]*"[^>]*>.*?</a>',s)
    print('PLUTO',path,len(a),a[0][:420] if a else '')
    if a:print('PLUTO',a[0][-410:])
    seen=set()
    for x in objects(s):
        if not any(k in x for k in ('name','title','slug','channels','items')):continue
        k=tuple(x)
        if k not in seen and len(seen)<10:
            seen.add(k)
            print('SCHEMA',str(k)[:240],str({k:v for k,v in x.items() if k in ('_id','id','name','title','slug','type')})[:145])
    print('PLUTO',len(seen),list(set(re.findall(r'href="(/gsa/[^"]*/category/[^"]+)"',s)))[:3])
