from records import *
from docx import Document
import unicodedata
paper=o/'ANUMAAN_Survey_Paper_v3'
doc=Document(paper.with_suffix('.docx'));pdf=fitz.open(paper.with_suffix('.pdf'))
def norm(s):return ''.join(unicodedata.normalize('NFKC',s).split()).replace('\xad','')
t=''.join(pg.get_text() for pg in pdf)
assert not re.search('[\ufffd\u25a1]',t)
text=norm(''.join(b[4] for pg in pdf for b in pg.get_text('blocks') if 50<b[1]<pg.rect.height-57))
items=[q.text for q in doc.paragraphs if q.text and q.style.name!='Reference']+[c.text for tb in doc.tables for row in tb.rows for c in row.cells]
bad=[x for x in items if norm(x) not in text]
print('Mismatch',len(bad),[x[:95] for x in bad][:6])
s=read(o/'ANUMAAN_Survey_Paper_v3.md')
b,r=s.split('## References\n')
ids={int(x) for x in re.findall(r'\[(\d+)(?=,|\])',b)}
assert ids==set(range(1,46))==set(map(int,re.findall(r'^\[(\d+)\]',r,re.M)))
assert len(re.findall('^@',read(o/'REFERENCES.bib'),re.M))==45
assert len(set(re.findall(r'https://doi.org/(\S+)',r)))==42
assert len(doc.tables)==6 and len(doc.inline_shapes)==10
assert sum(len(pg.get_images()) for pg in pdf)==10
assert len(pdf)>0
for j,pg in enumerate(pdf,1):
 assert any(b[4].strip()==str(j) for b in pg.get_text('blocks') if b[1]>pg.rect.height-60)
 assert all(0<=x[0]<x[2]<=pg.rect.width+1 and 0<=x[1]<x[3]<=pg.rect.height+1 for x in pg.get_text('blocks'))
for f in ('Figure 1','Figure 2','Figure 3','Figure 4','Figure 5','Figure 6','Figure 7','Figure 8','Figure 9','Figure 10',*['Table '+x for x in ('I','II','III','IV','V','VI')]):assert len(re.findall(f+r'\b',b))>=2,f
print('Paragraphs and cells',len(items),'Pages',len(pdf),'Refs',len(ids),'Tables',len(doc.tables),'Figures',len(doc.inline_shapes))
print('Core',len(R),'Unique DOI',len(set(x['doi_or_arxiv'] for x in R)))
print('Body words',len(' '.join(x.text for x in doc.paragraphs if x.style.name in ['Normal','Small']).split()))
print('Abstract',len(doc.paragraphs[3].text.split()))
assert not bad
