from urllib.request import urlopen
import re,collections
for path in ['movies/','tv-shows/','watch/live-tv/']:
    with urlopen('https://pluto.tv/gsa/'+path,timeout=25) as r:
        data=r.read().decode()
        links=re.findall(r'<a [^>]*href="(/gsa/[^"]*)"[^>]*>.*?</a>',data)
        print('PLUTO',r.url,len(links),collections.Counter('/'.join(x.split('/')[:4]) for x in links).most_common(10))
        print('PLUTO',links[:12])
        for a in re.findall(r'<a [^>]*href="/gsa/[^"]*"[^>]*>.*?</a>',data)[12:13]: print('PLUTO',a[:490],a[-150:])
        print('PLUTO',re.findall(r'.{0,70}(?:/channels/|/items/|/movies/|/series/).{0,80}',data)[-3:])
