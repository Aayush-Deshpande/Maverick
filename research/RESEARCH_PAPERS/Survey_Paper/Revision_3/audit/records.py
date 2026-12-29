from gather import *
o=Path(__file__).resolve().parents[1];a=o/'audit'
def read(f):return f.read_text(encoding='utf-8-sig')
def save(f,s):f.write_text(s,encoding='utf8')
from html import unescape
def clean(t):return ' '.join(unescape(t).replace('Uncertainty- Adaptive','Uncertainty-Adaptive').replace('—','-').split())
def date(m,k):return '-'.join(str(v).zfill(2) for v in (m.get(k) or {}).get('date-parts',[[]])[0])
def meta(d):
 m=json.loads(read(a/(d.replace('/','_')+'.json')))
 return dict(title=clean(m['title'][0]),authors=' and '.join(x['family'].title()+', '+x.get('given','') if x['family'].isupper() else x['family']+', '+x.get('given','') for x in m['author']),journal=clean(m['container-title'][0]),year=date(m,'published')[:4],volume=m['volume'] or '',number=m['issue'] or '',pages=m['page'] or m['article-number'] or '',doi=m['DOI'],issn=', '.join(m['ISSN'] or []),online=date(m,'published-online'),issue_date=date(m,'published-print'),registered=date(m,'published'))
M={i:meta(d) for i,d in enumerate(D[:36],1) if i!=35}
M[39]=meta('10.1214/22-AOS2244')
for i,title,names,venue,year,url in [(35,'A Unified Approach to Interpreting Model Predictions','Lundberg, Scott M. and Lee, Su-In','Advances in Neural Information Processing Systems 30',2017,'https://proceedings.neurips.cc/paper_files/paper/2017/hash/8a20a8621978632d76c43dfd28b67767-Abstract.html'),(37,'Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks','Lewis, Patrick and Perez, Ethan and Piktus, Aleksandra and Petroni, Fabio and Karpukhin, Vladimir and Goyal, Naman and Küttler, Heinrich and Lewis, Mike and Yih, Wen-tau and Rocktäschel, Tim and Riedel, Sebastian and Kiela, Douwe','Advances in Neural Information Processing Systems 33',2020,'https://proceedings.neurips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html'),(38,'ReAct: Synergizing Reasoning and Acting in Language Models','Yao, Shunyu and Zhao, Jeffrey and Yu, Dian and Du, Nan and Shafran, Izhak and Narasimhan, Karthik and Cao, Yuan','International Conference on Learning Representations',2023,'https://arxiv.org/abs/2210.03629')]:
 M[i]=dict(title=title,authors=names,booktitle=venue,year=str(year),url=url)
for i,d in {40:'10.1016/j.engappai.2025.113342',41:'10.3390/info17010016',42:'10.1016/j.jprocont.2026.103701',43:'10.32604/cmc.2026.077392',44:'10.1038/s41598-025-19957-w',46:'10.3390/s26020702',47:'10.1038/s41586-025-09029-4',48:'10.3390/pr12091902',49:'10.1038/s41598-023-44755-7',50:'10.3390/biomimetics11110838',51:'10.1049/dgt2.70029',52:'10.1109/jsen.2024.3451648',53:'10.1609/aaai.v36i7.20680',54:'10.1145/3219819.3219845',55:'10.1115/GT2014-27172',56:'10.3390/s25082378',59:'10.3390/aerospace12070645',60:'10.3390/s26072249',61:'10.3390/app162110864',62:'10.17531/ein/203458',63:'10.3390/electronics15102108',64:'10.1038/s41529-025-00557-y',65:'10.3390/info17010072',66:'10.1017/aer.2024.23',67:'10.1038/s42256-019-0048-x',68:'10.1038/s41586-021-04301-9'}.items():M[i]=meta(d)
del M[32]
M[55].update(journal='Proceedings of ASME Turbo Expo 2014',pages='GT2014-27172');M[62]['pages']='203458';M[54]['journal']='Proceedings of the 24th ACM SIGKDD International Conference on Knowledge Discovery and Data Mining';M[53]['journal']='Proceedings of the AAAI Conference on Artificial Intelligence'
M[16]['online']='2026-07-20';M[26]['online']='2026-11-09';M[7]['online']='2024-01-24'
def full(m):return ', '.join(' '.join(reversed(n.split(', '))) for n in m['authors'].split(' and '))
def bibliog(order):
 refs=[];bib=[]
 for j,i in enumerate(order,1):
  m=M[i];kind='article' if 'doi' in m else 'inproceedings'
  ns=m['authors'].split(' and ')
  authors=', '.join(' '.join('-'.join(z[0]+'.' for z in w.split('-') if z) for w in n.split(', ')[1].split())+' '+n.split(', ')[0] for n in ns[:6 if len(ns)<=6 else 1])+(' et al.' if len(ns)>6 else '')
  s=('Faizanbasha A., U. Rizwan' if i==30 else authors)+', “'+m['title']+'”, '+m.get('journal',m.get('booktitle',''))
  for k,prefix in [('volume','vol. '),('number','no. '),('pages','pp. ' if re.fullmatch(r'\d+-\d+',m.get('pages','')) else 'Paper ' if m.get('pages','').startswith('GT') else 'Art. ')]:
   if m.get(k):s+=', '+prefix+m[k]
  refs.append(f'[{j}] '+s+', '+m['year']+'. '+('https://doi.org/'+m['doi'] if 'doi'in m else m['url']))
  fields={('author' if k=='authors' else k):v for k,v in m.items() if v and k not in ['online','issue_date','registered']}
  bib.append('@'+kind+'{study'+str(i)+',\n'+',\n'.join('  '+k+' = {'+('{'+v+'}' if k=='title' else v).replace('&',r'\&')+'}' for k,v in fields.items())+'\n}')
 save(o/'REFERENCES.bib','\n\n'.join(bib)+'\n')
 return refs
def chart(order):
 lines=['# Paper selection and ANUMAAN relevance','','Library numbers match the numbered PDFs. Ref. denotes the manuscript citation. Click a title for the DOI record. ISSNs identify journals. A journal match alone does not verify an article record in Scopus. [Original evidence index](../README.md) · [Detailed extraction](ANUMAAN_Literature_Evidence_Matrix_v3.csv)','','| No. | Ref. | Paper and link | Authors | Journal and year | ISSN | Why selected | ANUMAAN connection |','|---|---|---|---|---|---|---|---|']
 rows=[]
 for i,l in enumerate(read(a/'evidence.txt').strip().splitlines(),1):
  s,task,data,sensors,split,method,result,limit,loc,why=l.split('|')
  r=R[i-1];m=M[i];ref=str(order.index(i)+1) if i in order else 'Pending'
  assert r['doi_or_arxiv'].lower()==m['doi'].lower()
  lines.append(f"| {i:02} | {ref} | [{m['title']}]({r['source']}) | {full(m)} | {m['journal']} ({m['year']}) | {m['issn']} | {task}. {result}. | {why}. |")
  file=next((p/'PapersPDF').glob(f'{i:02}_*.pdf'),None)
  status='Relevant sections inspected' if i<29 else ('Relevant sections inspected' if i==29 else 'Abstract and metadata only, full text unavailable')
  na='Not applicable' if i in (17,18,20,21,24) else 'Not verified in inspected passages'
  hz={3:'10 to 50 Hz (p. 10)',6:'1 Hz grid (p. 33)',7:'1 Hz (p. 5)',8:'10 Hz aligned grid (p. 10)',10:'1 Hz (Section 5)',12:'20 kHz (Section 4)',23:'5 s interval (p. 6)',29:'1 Hz (Section 3.1)'}.get(i,na)
  size={2:'Four benchmark scenarios (p. 1)',3:'Up to 60 channels, 16 retained (p. 10)',4:'FD001 to FD004 train and test counts in Table 2',5:'4 flights, 14,404 steps (p. 63)',6:'4 flights, 18.438 h (p. 5)',7:'Five test flights (results)',8:'47 flights x 5 seeds (Table 9 note)',10:'1335 healthy and 10 abnormal flights (Section 5)',12:'35 train, 10 validation and 5 test per state (p. 16)',13:'634 records (Table 3)',14:'70/30 split (p. 18)',16:'379 annotated flights (pp. 5 to 6)',17:'13 empirical studies (p. 3)',18:'140 questions (Table 4)',19:'220 primary cases (Table 5), 100 reports (Section 5.2)',20:'100 queries (Overall performance)',23:'4 injections (Table 4)',24:'500 process scenarios (Section 8.1)',28:'128 simulated units (p. 5, Table 2)',29:'294107 records (Section 3.1)'}.get(i,'Not verified in inspected passages')
  hold={5:'Nominal simulated flights',6:'Whole flight and airframe',8:'Whole flights',12:'Sample split only',13:'Record split only',14:'Window split only',16:'File-level validation',19:'Whole bearings',29:'No prospective independent engine test'}.get(i,na)
  rows.append(dict(observation_count_or_scope=size,sampling=hz,independence=hold,library=i,id=r['id'],reference=ref,**m,section=s,access=status,copy=file.name if file else ('Publisher HTML' if i==29 else 'Full text unavailable'),source=r['source'],scopus_journal=r['source_profile'],scopus_evidence=('Author preview' if i in [2,7,8,9,10,12,13,16,18,20,22,23,24,26] else 'Journal only'),task=task,dataset_and_provenance=data,observations_and_labels=sensors,setup_and_split=split,method=method,result=result,limitations=limit,locator=loc,relevance=why))
 save(o/'Paper_Chart.md','\n'.join(lines)+'\n')
 with (o/'ANUMAAN_Literature_Evidence_Matrix_v3.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':chart(list(range(1,30)))
