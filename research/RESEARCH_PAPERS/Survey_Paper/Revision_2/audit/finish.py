from records import *
import shutil,zipfile
paper='ANUMAAN_Survey_Paper_v2'
md=read(o/(paper+'.md'))
body,refs=md.split('## References\n')
bib=read(o/'REFERENCES.bib')
order=list(map(int,re.findall(r'@\w+\{study(\d+),',bib)))
assert len(order)==len(set(order))==39
matrix=list(csv.DictReader((o/'ANUMAAN_Literature_Evidence_Matrix_v2.csv').open(encoding='utf-8-sig')))
assert len(matrix)==len(R)==30
reg=['# Version 2 literature register','','Membership counts each publication once. Role describes its use in this survey. The journal DOI or the permanent conference link opens the source.','','| Ref. | Membership | Role | Exact title | DOI or link | Access or evidence basis |','|---|---|---|---|---|---|']
for j,i in enumerate(order,1):
 m=M[i];title=m['title'];d=m.get('doi');url='https://doi.org/'+d if d else m['url']
 r=refs.strip().split('\n\n')[j-1]
 assert r.startswith(f'[{j}] ') and title in r and (d or url) in r
 if i<=30:
  row=matrix[i-1]
  assert row['doi'].lower()==R[i-1]['doi_or_arxiv'].lower()==d.lower() and row['reference']==str(j)
  group=f'Core {i:02}';access=row['access']
  if i==15:access+=' including revised publisher sections'
 else:
  group='Additional';access={32:'Publisher abstract and metadata',34:'Publisher scope and metadata'}.get(i,'Method or comparison only, full reading not established')
 role='Review' if i in (17,21,32,34) else 'Foundation' if i in (1,11,31,35,36,37,38) else 'Statistical method' if i==39 else 'Comparative study' if i==33 else 'Policy context only' if i==30 else 'Dataset' if i==28 else 'Application or evaluation'
 reg.append(f"| {j} | {group} | {role} | {title} | [{d or 'Proceedings or manuscript'}]({url}) | {access} |")
assert chr(8212) not in md and '5?6' not in md
save(o/'Literature_Register.md','\n'.join(reg)+'\n')
for ext in ['docx','pdf']:
 f=o/(paper+'.'+ext);dest=o.parents[3]/f.name
 assert dest.parent.name=='PS054'
 if dest.exists():assert dest.read_bytes()==f.read_bytes()
 else:shutil.copyfile(f,dest)
 assert dest.read_bytes()==f.read_bytes()
with zipfile.ZipFile(o/'ANUMAAN_v2.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in list(o.glob('ANUMAAN_*.*'))+list(o.glob('*.bib'))+list((o/'FIGURES').glob('Fig*'))+[o/'Literature_Register.md',o/'Paper_Chart.md',o/'HANDOFF.md']:
  if f.suffix!='.zip':z.write(f,f.relative_to(o))
with zipfile.ZipFile(o/'ANUMAAN_v2.zip') as z:assert z.testzip() is None
print(len(matrix),len(order),'validated')
