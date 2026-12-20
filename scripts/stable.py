from pathlib import Path
import re, json, hashlib, unicodedata
from urllib.parse import urlsplit
root = Path('playlists')
out = root / 'routes'
out.mkdir(exist_ok=True)
base = 'https://echo-tv.mehmetbahar196842.workers.dev/live/'
groups = {}
entries = []
meta = None
for line in (root/'dunya.m3u').read_text(encoding='utf-8-sig').splitlines():
    line = line.strip()
    if line.startswith('#EXTINF:'):
        meta = line
        opts = []
    elif meta and line.startswith('#'):
        opts.append(line)
    elif meta and line:
        u = urlsplit(line)
        if u.scheme in ('http','https') and u.hostname and not u.username and not u.password:
            def field(k):
                m = re.search(r'\b'+k+r'="([^"]*)"',meta)
                return m[1].strip() if m else ''
            name = re.sub(r'^#EXTINF:(?:"[^"]*"|[^",])*,','',meta).strip()
            short = re.sub(r'\s*[\[(](?:\d+[pi]|HD|FHD|SD|Geo-blocked|Not 24/7)[\])]', '',name,flags=re.I).strip()
            identity = (field('tvg-id') or field('group-title')+'|'+short).casefold()
            key = hashlib.sha256(unicodedata.normalize('NFC',identity).encode()).hexdigest()[:20]
            groups.setdefault(key,{}).setdefault(line, None)
            entries.append((key,line,meta,opts))
        meta = None
if len(entries)<1000: raise ValueError('Eksik liste')
maps = {f'{i:x}':{} for i in range(16)}
for key,urls in groups.items():
    for idx,url in enumerate(urls):
        slug = key if not idx else f'{key}-{idx+1}'
        urls[url]=slug
        maps[key[0]][slug]=url
lines=['#EXTM3U']
for key,url,meta,opts in entries:
    route=groups[key][url]
    lines.extend([meta,*opts,base+route+'.m3u8'])
    if '88.212.7.14/live/bbc_first/index.m3u8' in url:
        print('BBC_ROUTE',route,meta[:180])
for k,table in maps.items():
    (out/(k+'.json')).write_text(json.dumps(table,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
(root/'sabit.m3u').write_text('\n'.join(lines)+'\n')
print('STABLE',len(entries))
