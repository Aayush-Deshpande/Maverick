"""Documented supplementary search: 8 queries on OpenAlex and Crossref, first 100 records each, journal articles from 2020 on."""
import json,re,csv,html,urllib.request as u,urllib.parse as q,concurrent.futures as cf,datetime,time
from pathlib import Path
o=Path(__file__).parent
Q=['UAV piston engine fault diagnosis','unmanned aerial vehicle engine health monitoring','UAV engine remaining useful life prediction','aircraft piston engine anomaly detection machine learning','digital twin aircraft engine fault diagnosis','UAV flight data anomaly detection deep learning','simulation to real transfer engine fault diagnosis','large language model aircraft maintenance fault diagnosis']
H={'User-Agent':'literature-search-script/1.0'}
def get(url):
    for k in range(4):
        try:return json.load(u.urlopen(u.Request(url,headers=H),timeout=40))
        except Exception as e:err=e;time.sleep(2+3*k)
    raise err
norm=lambda t:re.sub(r'[^a-z0-9]','',html.unescape(re.sub('<.*?>','',t or '')).lower())
def oa(x):
    d=get('https://api.openalex.org/works?per-page=100&filter=from_publication_date:2020-01-01,type:article&search='+q.quote(x))
    return 'OpenAlex',x,d['meta']['count'],[dict(title=w['title'] or '',doi=(w['doi'] or '').replace('https://doi.org/','').lower(),year=w['publication_year'],venue=((w.get('primary_location') or {}).get('source') or {}).get('display_name') or '',kind=((w.get('primary_location') or {}).get('source') or {}).get('type') or '',oa=(w.get('best_oa_location') or {}).get('pdf_url') or '') for w in d['results']]
def cr(x):
    d=get('https://api.crossref.org/works?rows=100&filter=from-pub-date:2020-01-01,type:journal-article&query.bibliographic='+q.quote(x))['message']
    return 'Crossref',x,d['total-results'],[dict(title=(w.get('title') or [''])[0],doi=w['DOI'].lower(),year=w['issued']['date-parts'][0][0],venue=(w.get('container-title') or [''])[0],kind='journal',oa='') for w in d['items']]
if __name__=='__main__':
    R=[]
    with cf.ThreadPoolExecutor(3) as e:
        F=[e.submit(f,x) for x in Q for f in (oa,cr)]
        for f in F:
            try:R.append(f.result())
            except Exception as ex:print('failed',ex)
    seen={};log=[]
    for src,x,total,items in R:
        new=0
        for w in items:
            k=w['doi'] or norm(w['title']);t=norm(w['title'])
            if not t:continue
            hit=next((z for z in (k,t) if z in seen),None)
            if hit is None:seen[k]=seen[t]=w;w['queries']=[x];w['source']=src;new+=1
            else:
                if x not in seen[hit]['queries']:seen[hit]['queries'].append(x)
                if w['oa'] and not seen[hit]['oa']:seen[hit]['oa']=w['oa']
        log.append((src,x,total,len(items),new))
    uniq=list({id(w):w for w in seen.values()}.values())
    with (o/'query_log.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['date','source','query','records reported by the service','retrieved','new after removing duplicates']);w.writerows([(datetime.date.today().isoformat(),*l) for l in log])
    with (o/'records.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,['title','doi','year','venue','kind','source','oa','queries']);w.writeheader();w.writerows([{**r,'queries':' | '.join(r['queries'])} for r in uniq])
    for l in log:print(*l)
    print('retrieved',sum(l[3] for l in log),'unique',len(uniq))
