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
from pathlib import Path
import re,json,html
root=Path('playlists')
live={}
for slug in ['avusturya','almanya','isvicre']:
    src=root/'countries'/(slug+'.m3u')
    if not src.exists():continue
    for line in src.read_text().splitlines():
        if line.startswith('#EXTINF:'): info=line
        if not line.startswith('https://echo-tv.'):continue
        img=re.search(r'tvg-logo="(https://images.pluto.tv/channels/([0-9a-f]{24})/[^"]*)"',info)
        if not img:continue
        key=img[2]
        route='/'+line.rsplit('/',1)[1]
        name=info.split('",',1)[-1]
        live[key]=dict(name=name,logo=img[1],url='https://pluto.tv/gsa/live-tv/'+key,play=route)

catalog={'movies':{},'shows':{}}
paths=['/gsa/movies/','/gsa/shows/','/gsa/watch/live-tv/']
queue=set(paths)
channels={}
for path in paths:
    try:s=page(path)
    except Exception as e:
        print('PLUTO skip',path,str(e)[:80]);continue
    for p in sorted(set(re.findall(r'href="(/gsa/(?:movies|shows|watch/live-tv)/category/[a-z0-9-]+/)"',s))):
        if p not in queue and len(queue)<88:
            queue.add(p);paths.append(p)
    before=sum(map(len,catalog.values()))
    for x in objects(s):
        href=x.get('href') or ''
        if not isinstance(href,str):continue
        if x.get('channelName') and href:
            if not channels:print('PLUTO channel',str({k:x.get(k) for k in ('originId','channelName','href','resolvedfilePathLogo','slug')})[:380])
            pic=re.search(r'/channels/([a-f0-9]{24})/',x.get('resolvedfilePathLogo') or '')
            key=pic[1] if pic else str(x.get('originId') or x['id'])
            channels[key]=dict(name=x['channelName'],logo=x.get('resolvedfilePathLogo') or '',url='https://pluto.tv/gsa/'+href[href.index('watch/'):] if 'watch/' in href else 'https://pluto.tv/gsa/watch/live-tv/')
        m=re.fullmatch(r'/(?:gsa/|de/)?(movies|shows)/([^/?#]+)/?',href)
        if not m or not isinstance(x.get('title'),str) or not x['title'] or m[2]=='category':continue
        kind=m[1]
        if not catalog[kind]:print('PLUTO item',str({k:x.get(k) for k in ('title','href','thumb','contentType')})[:350])
        logo=x.get('thumb') or ''
        catalog[kind][m[2]]=dict(name=x['title'],url='https://pluto.tv/gsa/'+kind+'/'+m[2]+'/',logo=logo if isinstance(logo,str) and logo.startswith('https://') else '')
    print('PAGE',path,sum(map(len,catalog.values()))-before,len(channels))
    time.sleep(.45)
print('PLUTO counts',len(live),len(channels),len(live.keys() & channels.keys()),[len(x) for x in catalog.values()])
def norm(s):return re.sub('[^a-z0-9]','',s.lower().replace(' (germany)',''))
byname={norm(x['name']):k for k,x in live.items()}
for k,x in channels.items():
    match=k if k in live else byname.get(norm(x['name']))
    if match:
        live[match].update(x)
    else:live[k]=x
for key,x in live.items():
    if not x.get('play') and re.fullmatch('[a-f0-9]{24}',key):
        x['play']='/pluto-'+key+'.m3u8'
catalog['live']=live
folder=root/'pluto'
folder.mkdir(exist_ok=True)
for kind,items in catalog.items():
    dest=folder/(kind+'.json')
    rows=sorted(items.values(),key=lambda x:x['name'].casefold())
    if not rows or (dest.exists() and len(rows)<len(json.loads(dest.read_text()))*.8):
        raise ValueError('Eksik '+kind)
    dest.write_text(json.dumps(rows,ensure_ascii=False,indent=1)+'\n')

routes=root/'routes/name-p.json'
table=json.loads(routes.read_text())
for x in live.values():
    m=re.fullmatch(r'/(pluto-([a-f0-9]{24}))\.m3u8',x.get('play',''))
    if m:table[m[1]]='https://jmp2.uk/plu-'+m[2]+'.m3u8'
routes.write_text(json.dumps(table,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
