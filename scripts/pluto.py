from urllib.request import urlopen
import re
for path in ['robots.txt','sitemap.xml','gsa/movies/','gsa/series/','gsa/watch/live-tv/']:
    try:
        with urlopen('https://pluto.tv/'+path,timeout=18) as r:
            data=r.read().decode('utf8','replace')
            print('PLUTO',r.url,len(data),data[:350] if path.endswith(('xml','txt')) else re.findall(r'href="([^"]*(?:movies/|series/|live-tv/|on-demand/)[^"]*)"',data)[:4])
            if path.endswith('xml'):print('PLUTO',re.findall(r'<loc>([^<]*gsa[^<]*)',data)[:8])
    except Exception as e: print('PLUTO',path,e)
