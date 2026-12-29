from pathlib import Path
import pymupdf as fitz,re
from PIL import Image
o=Path(__file__).resolve().parents[1];doc=fitz.open(o/'ANUMAAN_Survey_Paper_v3.pdf')
for start in range(0,len(doc),9):
 sheet=Image.new('RGB',(3*329,3*464),'#cccccc')
 for j in range(start,min(start+9,len(doc))):
  page=doc[j];txt=page.get_text();px=page.get_pixmap(matrix=fitz.Matrix(1.35,1.35))
  im=Image.frombytes('RGB',(px.width,px.height),px.samples)
  im.save(o/'audit'/f'page{j+1}.png');im.thumbnail((326,461));sheet.paste(im,((j-start)%3*329,(j-start)//3*464))
  body=[b for b in page.get_text('blocks') if b[1]>55 and b[1]<785]
  print(j+1,len(txt),round(max(b[3] for b in body)),body[0][4][:23].strip(),body[-1][4][-28:].strip().replace('\n',' '),''.join(x for x in txt if x in '�□'))
 sheet.save(o/'audit'/f'sheet{start}.jpg',quality=92)

