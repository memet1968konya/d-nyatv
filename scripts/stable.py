from pathlib import Path
import re, json, hashlib, unicodedata
from urllib.parse import urlsplit
root = Path('playlists')
out = root / 'routes'
out.mkdir(exist_ok=True)
base = 'https://echo-tv.mehmetbahar196842.workers.dev/'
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
            entries.append((key,line,meta,opts,short,field("group-title") or "Diğer"))
        meta = None
if len(entries)<1000: raise ValueError('Eksik liste')
maps = {f'{i:x}':{} for i in range(16)}
for key,urls in groups.items():
    for idx,url in enumerate(urls):
        slug = key if not idx else f'{key}-{idx+1}'
        urls[url]=slug
        maps[key[0]][slug]=url
lines=['#EXTM3U']
names = {"United States":"abd","Afghanistan":"afganistan","Germany":"almanya","Andorra":"andorra","Angola":"angola","Antigua & Barbuda":"antiguavebarbuda","Argentina":"arjantin","Albania":"arnavutluk","Aruba":"aruba","Australia":"avustralya","Austria":"avusturya","Azerbaijan":"azerbaycan","Bahamas":"bahamalar","Bahrain":"bahreyn","Bangladesh":"banglades","Western Sahara":"batisahra","Belarus":"belarus","Belgium":"belcika","Belize":"belize","Benin":"benin","United Arab Emirates":"birlesikarapemirlikleri","United Kingdom":"ingiltere","Bolivia":"bolivya","Bosnia & Herzegovina":"bosnahersek","Brazil":"brezilya","British Virgin Islands":"britanyavirjinadalari","Brunei":"brunei","Bulgaria":"bulgaristan","Burkina Faso":"burkinafaso","Burundi":"burundi","Cape Verde":"caboverde","Algeria":"cezayir","Côte d’Ivoire":"cotedivoire","Curaçao":"curacao","Chad":"cad","Czechia":"cekya","China":"cin","Hong Kong SAR China":"cinhongkongoib","Macao SAR China":"cinmakaooib","Denmark":"danimarka","Dominican Republic":"dominikcumhuriyeti","Ecuador":"ekvador","Equatorial Guinea":"ekvatorginesi","El Salvador":"elsalvador","Indonesia":"endonezya","Eritrea":"eritre","Armenia":"ermenistan","Estonia":"estonya","Ethiopia":"etiyopya","Morocco":"fas","Philippines":"filipinler","Palestinian Territories":"filistinbolgeleri","Finland":"finlandiya","France":"fransa","French Guiana":"fransizguyanasi","Ghana":"gana","Guinea":"gine","Guadeloupe":"guadeloupe","Guam":"guam","Guatemala":"guatemala","Guyana":"guyana","South Africa":"guneyafrika","South Korea":"guneykore","South Sudan":"guneysudan","Georgia":"gurcistan","Haiti":"haiti","Croatia":"hirvatistan","India":"hindistan","Netherlands":"hollanda","Honduras":"honduras","Iraq":"irak","Iran":"iran","Ireland":"irlanda","Spain":"ispanya","Israel":"israil","Sweden":"isvec","Switzerland":"isvicre","Italy":"italya","Iceland":"izlanda","Jamaica":"jamaika","Japan":"japonya","Cambodia":"kambocya","Cameroon":"kamerun","Canada":"kanada","Montenegro":"karadag","Caribbean Netherlands":"karayiphollandasi","Qatar":"katar","Kazakhstan":"kazakistan","Kenya":"kenya","Cyprus":"kibris","Kyrgyzstan":"kirgizistan","Colombia":"kolombiya","Congo - Brazzaville":"kongobrazavil","Congo - Kinshasa":"kongokinsasa","Kosovo":"kosova","Costa Rica":"kostarika","Kuwait":"kuveyt","North Korea":"kuzeykore","North Macedonia":"kuzeymakedonya","Cuba":"kuba","Laos":"laos","Latvia":"letonya","Libya":"libya","Lithuania":"litvanya","Lebanon":"lubnan","Luxembourg":"luksemburg","Hungary":"macaristan","Malawi":"malavi","Maldives":"maldivler","Malaysia":"malezya","Mali":"mali","Malta":"malta","Martinique":"martinik","Mexico":"meksika","Egypt":"misir","Mongolia":"mogolistan","Moldova":"moldova","Monaco":"monako","Mauritania":"moritanya","Mozambique":"mozambik","Myanmar (Burma)":"myanmarburma","Namibia":"namibya","Nepal":"nepal","Niger":"nijer","Nigeria":"nijerya","Nicaragua":"nikaragua","Norway":"norvec","Uzbekistan":"ozbekistan","Pakistan":"pakistan","Panama":"panama","Papua New Guinea":"papuayenigine","Paraguay":"paraguay","Peru":"peru","Poland":"polonya","Portugal":"portekiz","Puerto Rico":"portoriko","Romania":"romanya","Rwanda":"ruanda","Russia":"rusya","St. Kitts & Nevis":"saintkittsvenevis","St. Lucia":"saintlucia","St. Vincent & Grenadines":"saintvincentvegrenadinler","San Marino":"sanmarino","Senegal":"senegal","Serbia":"sirbistan","Sierra Leone":"sierraleone","Singapore":"singapur","Sint Maarten":"sintmaarten","Slovakia":"slovakya","Slovenia":"slovenya","Somalia":"somali","Sri Lanka":"srilanka","Sudan":"sudan","Suriname":"surinam","Syria":"suriye","Saudi Arabia":"suudiarabistan","Chile":"sili","Tajikistan":"tacikistan","Tanzania":"tanzanya","Thailand":"tayland","Taiwan":"tayvan","Togo":"togo","Trinidad & Tobago":"trinidadvetobago","Tunisia":"tunus","Türkiye":"turkiye","Turkmenistan":"turkmenistan","Uganda":"uganda","Ukraine":"ukrayna","Oman":"umman","Uruguay":"uruguay","Jordan":"urdun","Vatican City":"vatikan","Venezuela":"venezuela","Vietnam":"vietnam","Yemen":"yemen","New Caledonia":"yenikaledonya","New Zealand":"yenizelanda","Greece":"yunanistan","Zimbabwe":"zimbabve","Turkey":"turkiye"}
def slugify(txt):
    ascii_name=unicodedata.normalize('NFKD',txt.lower().replace('ı','i')).encode('ascii','ignore').decode()
    return re.sub('[^a-z0-9]+','-',ascii_name).strip('-')[:72].rstrip('-')
registry=root/'aliases.json'
aliases=json.loads(registry.read_text()) if registry.exists() else {'b423bcb349bcfd9d1bc9':'bbc-first'}
used=set(aliases.values())
countries={}
countryfiles={}
buckets={}
for key,url,meta,opts,short,country in entries:
    route=groups[key][url]
    if route not in aliases:
        stem=slugify(short) or 'kanal'
        alias=stem
        n=1
        while alias in used:
            n+=1
            alias=f'{stem}-{n}'
        used.add(alias)
        aliases[route]=alias
    alias=aliases[route]
    buckets.setdefault(alias[0],{})[alias]=url
    slug=names.get(country) or slugify(country) or 'diger'
    countries[country]=slug
    block=[meta,*opts,base+alias+'.m3u8']
    lines.extend(block)
    countryfiles.setdefault(slug,['#EXTM3U']).extend(block)
if 'avusturya' not in countryfiles: raise ValueError(str(list(countries)[:25]))
for k,table in maps.items():
    (out/(k+'.json')).write_text(json.dumps(table,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
def save(file,table):
    file.write_text(json.dumps(table,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
save(registry,aliases)
save(root/'countries.json',countries)
folder=root/'countries'
folder.mkdir(exist_ok=True)
for old in folder.glob('*.m3u'):
    old.unlink()
for k,table in countryfiles.items():
    (folder/(k+'.m3u')).write_text('\n'.join(table)+'\n')
pluto=root/'pluto/live.json'
if pluto.exists():
    for x in json.loads(pluto.read_text()):
        m=re.fullmatch(r'/(pluto-([a-f0-9]{24}))\.m3u8',x.get('play',''))
        if m:buckets.setdefault('p',{})[m[1]]='https://jmp2.uk/plu-'+m[2]+'.m3u8'
for k in 'abcdefghijklmnopqrstuvwxyz0123456789':
    save(out/('name-'+k+'.json'),buckets.get(k,{}))
(root/'sabit.m3u').write_text('\n'.join(lines)+'\n')
print('COUNTRIES',len(countryfiles),'AUSTRIA',sum(s.startswith('#EXTINF:') for s in countryfiles['avusturya']))
