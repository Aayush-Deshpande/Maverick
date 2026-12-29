"""Writes the literature register and copies the finished paper to the project root."""
from records import *
import shutil
paper='ANUMAAN_Survey_Paper_v3';bib=read(o/'REFERENCES.bib');order=list(map(int,re.findall(r'@\w+\{study(\d+),',bib)))
assert len(order)==len(set(order))==len(M)==45
APP=[1,3,28,8,5,6,7,10,9,33,41,12,14,15,13,16,40,42,29,25,4,26,27,43,44,20,18,19,22,23,24,2];assert len(set(APP))==32
special={15:'Application study, manuscript version read',42:'Application study, author version read',30:'Abstract only',34:'Review, read in part online',47:'Context, fly research'}
kind=lambda i:special.get(i) or ('Application study' if i in APP else 'Review' if i in (17,21,46) else 'General method')
reg=['# Literature register, version 3','','32 application studies, 4 reviews, 7 general methods, 1 context paper, 1 study known from its abstract. No. is the library number used in body.txt.','','| Ref. | No. | Role and access | Title | Link |','|---|---|---|---|---|']
for j,i in enumerate(order,1):
 m=M[i];url='https://doi.org/'+m['doi'] if m.get('doi') else m['url'];reg.append(f"| {j} | {i} | {kind(i)} | {m['title']} | [link]({url}) |")
assert chr(8212) not in read(o/(paper+'.md'))
save(o/'Literature_Register.md','\n'.join(reg)+'\n')
for ext in ('docx','pdf'):
 f=o/(paper+'.'+ext);dest=o.parents[3]/f.name;assert dest.parent.name=='PS054'
 if dest.exists() and dest.read_bytes()!=f.read_bytes():raise SystemExit(f'{dest} differs: move it away first')
 shutil.copyfile(f,dest)
print(len(order),'sources registered, paper copied')
