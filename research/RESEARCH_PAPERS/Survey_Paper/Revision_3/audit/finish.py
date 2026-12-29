"""Writes the literature register and copies the finished paper to the project root."""
from records import *
import shutil
paper='ANUMAAN_Survey_Paper_v3';bib=read(o/'REFERENCES.bib');order=list(map(int,re.findall(r'@\w+\{study(\d+),',bib)))
assert len(order)==len(set(order))==len(M)==64
APP=[12,48,49,29,1,3,8,14,50,20,66,5,6,7,10,55,59,13,15,16,28,4,25,26,27,43,44,60,62,63,64,9,33,41,54,65,40,42,56,61,2,18,19,22,23,24];assert len(set(APP))==46
special={15:'Application study, manuscript version read',42:'Application study, author version read',30:'Mission-abort study, abstract only',51:'Review, abstract only',52:'Review, abstract only',34:'Review, read in part online'}
kind=lambda i:special.get(i) or ('Application study' if i in APP else 'Review' if i in (17,21,46) else 'General method or background')
reg=['# Literature register, version 3','','46 application studies, 6 reviews, 11 general methods or background papers, 1 mission-abort study known from its abstract. No. is the library number used in body.txt.','','| Ref. | No. | Role and access | Title | Link |','|---|---|---|---|---|']
for j,i in enumerate(order,1):
 m=M[i];url='https://doi.org/'+m['doi'] if m.get('doi') else m['url'];reg.append(f"| {j} | {i} | {kind(i)} | {m['title']} | [link]({url}) |")
assert chr(8212) not in read(o/(paper+'.md'))
save(o/'Literature_Register.md','\n'.join(reg)+'\n')
for ext in ('docx','pdf'):
 f=o/(paper+'.'+ext);dest=o.parents[3]/f.name;assert dest.parent.name=='PS054'
 if dest.exists() and dest.read_bytes()!=f.read_bytes():raise SystemExit(f'{dest} differs: move it away first')
 shutil.copyfile(f,dest)
print(len(order),'sources registered, paper copied')
