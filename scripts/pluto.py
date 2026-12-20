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
for path in ['/gsa/shows/','/gsa/watch/live-tv/','/gsa/movies/category/crime/']:
    s=page(path)
    print('PLUTO',path,list(dict.fromkeys(re.findall(r'href="(/gsa/[^"]+)"',s)))[-10:])
    seen=set()
    for x in objects(s):
        if not any(k in x for k in ('name','title','slug','channels','items','channelId','seriesId','episodeId')):continue
        k=tuple(x)
        if k not in seen and len(k)<80:
            seen.add(k)
            if len(seen)>8:print('XSC',str(k)[:230],str({k:v for k,v in x.items() if k in ('_id','id','name','title','slug','type','href','channelId','seriesId')})[:145])
