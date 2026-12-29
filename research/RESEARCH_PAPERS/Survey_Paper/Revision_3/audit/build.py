from records import *
from docx import Document
from docx.shared import Pt,Inches,Mm,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH as A
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.section import WD_SECTION,WD_ORIENT
s=read(a/'body.txt')
import os
LEAD=float(os.environ.get('LEAD','1.0'))          # LEAD=1.5 gives the line spacing of the college rules
order=[]
def ren(m):
 i=int(m[1])
 if i not in order:order.append(i)
 return '['+str(order.index(i)+1)
s=re.sub(r'\[(\d+)(?=,|\])',ren,s)
SUPP=os.environ.get('SUPP')
if SUPP:s='# Supplementary Table S1\n\nThis table describes the 46 application studies of the survey “Digital-Twin-Enabled AI for UAV Engine Health Monitoring”. Reference numbers are those of the main paper. The second line in a cell, set in italics, gives the test and the relevance for UAV engines.\n\n'+re.sub(r'\[(\d+)(?=,|\])',ren,read(a/'table_s1.txt')).replace('@T IV|','@T S1|')
assert set(order)==set(M),set(M)-set(order)-{30}
refs=bibliog(order);chart(order)
doc=Document();sec=doc.sections[0];sec.page_width=Mm(210);sec.page_height=Mm(297)
sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Inches(1)
sec.header_distance=sec.footer_distance=Mm(12)
def style(n,size,bold=False,space=6,lead=1.5,align=A.JUSTIFY,before=0,keep=False,color='000000'):
 st=doc.styles[n] if n in doc.styles else doc.styles.add_style(n,WD_STYLE_TYPE.PARAGRAPH)
 st.font.name='Times New Roman';st.font.size=Pt(size);st.font.bold=bold;st.font.italic=False;st.font.color.rgb=RGBColor.from_string(color)
 for k in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme']:st.element.rPr.rFonts.attrib.pop(qn('w:'+k),None)
 pf=st.paragraph_format;pf.line_spacing=lead;pf.space_after=Pt(space);pf.space_before=Pt(before);pf.alignment=align;pf.keep_with_next=keep;pf.widow_control=True
 if n in ['Title','Heading 1','Heading 2','Caption','Reference','Equation']:pf.keep_together=True
 if n=='Title':
  for z in st.element.pPr.findall(qn('w:pBdr')):st.element.pPr.remove(z)
style('Normal',12,space=6,lead=LEAD);style('Title',16,True,9,1.1,A.CENTER,0,True)
style('Heading 1',14,True,5,1.0,A.LEFT,10,True);style('Heading 2',12,True,3,1.0,A.LEFT,6,True)
style('Small',11,False,6,LEAD);style('Byline',11,False,8,1.1,A.CENTER,0,True)
style('Caption',10,False,7,1.1,A.LEFT,3,False,'20394B')
style('Cell',9.5,False,1,1.02,A.LEFT,1);style('CellS',9,False,0.5,1.0,A.LEFT,0.5);style('Reference',10,False,2,1.0,A.LEFT,0)
style('Equation',12,False,6,1.0,A.CENTER,2)
style('Running',9,False,0,1,A.LEFT,0,False,'455966')
h=sec.header.paragraphs[0];h.style='Running';h.text='Digital-Twin-Enabled AI for UAV Engine Health Monitoring'
f=sec.footer.paragraphs[0];f.style='Running';f.alignment=A.RIGHT;field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');f._p.append(field)
def borders(cell,**kw):
 pr=cell._tc.get_or_add_tcPr();b=OxmlElement('w:tcBorders')
 for side in ('top','bottom'):
  if side in kw:
   e=OxmlElement('w:'+side);e.set(qn('w:val'),'single');e.set(qn('w:sz'),str(kw[side]));e.set(qn('w:color'),'000000');b.append(e)
 pr.append(b)
def table(lines):
 num,caption=lines[0][3:].split('|')
 q=doc.add_paragraph(style='Caption');q.add_run('Table '+num+'. ').bold=True;q.add_run(caption);q.paragraph_format.keep_with_next=True
 n=len(lines[1].split('|'));t=doc.add_table(rows=0,cols=n);t.autofit=False
 widths={3:[1.72,2.2,2.34],4:[1.15,1.75,1.75,1.61],5:[1.45,1.07,1.34,1.15,1.25]}[n]
 if lines[1].endswith('|Stage|Section'):widths=[3.75,1.85,.66]
 if lines[1].startswith('Stage|Report'):widths=[1.0,1.85,1.6,1.81]
 for col,w in zip(t.columns,widths):col.width=Inches(w)
 for j,l in enumerate(lines[1:]):
  rr=t.add_row();pr=rr._tr.get_or_add_trPr();pr.append(OxmlElement('w:cantSplit'))
  if j==0:pr.append(OxmlElement('w:tblHeader'))
  grp=l.startswith('@G ');vals=[l[3:]]+['']*(n-1) if grp else l.split('|');assert len(vals)==n,l
  for k,(cell,v) in enumerate(zip(rr.cells,vals)):
   cell.width=Inches(widths[k]);last=j==len(lines)-2;borders(cell,**({'top':10,'bottom':6} if j==0 else {'bottom':10} if last else {'bottom':2} if n==5 or grp else {}))
   z=cell.paragraphs[0];z.style='Cell' if n<5 else 'CellS';z.paragraph_format.keep_with_next=(j<len(lines)-2) if n<5 else (j==0 or grp)
   v,_,second=v.partition('~');r=z.add_run(v);r.bold=j==0 or grp;r.italic=grp
   if second:z2=cell.add_paragraph(second,z.style);z2.paragraph_format.keep_with_next=z.paragraph_format.keep_with_next;z2.runs[0].italic=True;z2.runs[0].bold=j==0
   if grp and k==0:cell.merge(rr.cells[-1])
   if grp:break
 gap=doc.add_paragraph();gap.paragraph_format.space_after=Pt(0);gap.paragraph_format.line_spacing=Pt(7)
def link(q,url):
 rid=doc.part.relate_to(url,'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',is_external=True)
 e=OxmlElement('w:hyperlink');e.set(qn('r:id'),rid);run=q.add_run(url);run.font.color.rgb=RGBColor.from_string('1F4E79');e.append(run._r);q._p.append(e)
WIDE={}
md=[];mode='';rows=[]
for l in s.splitlines():
 if not l:continue
 if l.startswith('@T '):rows=[l];continue
 if l=='@E':
  table(rows);num,cap=rows[0][3:].split('|')
  md.append('**Table '+num+'. '+cap+'**\n\n|' +rows[1]+'|\n|'+'---|'*len(rows[1].split('|'))+'\n'+'\n'.join('|'+('*'+z[3:]+'*'+'|'*(len(rows[1].split('|'))-1) if z.startswith('@G ') else z)+'|' for z in rows[2:]));rows=[];continue
 if rows:rows.append(l);continue
 if l.startswith('@F '):
  num,cap=l[3:].split('|');pic='FIGURES/Fig'+num+'.png';q=doc.add_paragraph();q.alignment=A.CENTER;q.paragraph_format.keep_with_next=True;q.paragraph_format.line_spacing=1;q.paragraph_format.space_after=Pt(1)
  shape=q.add_run().add_picture(str(o/pic),width=Inches(WIDE.get(num,6.21)));shape._inline.docPr.set('descr',re.sub(r'\s*\[.*?\]','',cap));c=doc.add_paragraph(style='Caption');c.add_run('Figure '+num+'. ').bold=True;c.add_run(cap)
  md.append('![Figure '+num+']('+pic+')\n\n**Figure '+num+'.** '+cap);continue
 if l in ('@L','@P'):
  ns=doc.add_section(WD_SECTION.NEW_PAGE);wide=l=='@L';ns.orientation=WD_ORIENT.LANDSCAPE if wide else WD_ORIENT.PORTRAIT
  ns.page_width,ns.page_height=(Mm(297),Mm(210)) if wide else (Mm(210),Mm(297));ns.left_margin=ns.right_margin=Inches(.87) if wide else Inches(1);continue
 md.append(l.replace('@Q ',''))
 if l.startswith('# '):doc.add_paragraph(l[2:],'Title');doc.core_properties.title=l[2:]
 elif l.startswith('@By '):
  names,dept,college=l[4:].split('|')
  md[-1]='**'+names+'**  \n'+dept+'  \n'+college
  by=doc.add_paragraph(style='Byline')
  by.add_run(names).bold=True
  by.add_run('\n'+dept+'\n'+college)
  doc.core_properties.author=names
 elif l.startswith('## '):mode=l[3:];doc.add_heading(mode,level=1)
 elif l.startswith('### '):doc.add_heading(l[4:],level=2)
 elif l.startswith('@Q '):doc.add_paragraph(l[3:],'Equation')
 elif l.startswith('@K '):q=doc.add_paragraph(style='Small');q.add_run('Keywords: ').bold=True;q.add_run(l[3:]+'.');md[-1]='**Keywords:** '+l[3:]+'.'
 else:doc.add_paragraph(l,'Small' if mode=='Abstract' else 'Normal')
if SUPP:doc.save(o/'ANUMAAN_Survey_Supplementary_S1.docx');raise SystemExit('supplement saved')
h=doc.add_heading('References',level=1)
for r in refs:
 txt,url=re.match(r'(.*?)(https://\S+)$',r,re.S).groups();q=doc.add_paragraph(txt,'Reference');link(q,url);q.paragraph_format.left_indent=Mm(8);q.paragraph_format.first_line_indent=Mm(-8)
doc.core_properties.last_modified_by=''
save(o/'ANUMAAN_Survey_Paper_v3.md','\n\n'.join(x.replace('~','<br>') for x in md+['## References']+refs)+'\n')
doc.save(o/'ANUMAAN_Survey_Paper_v3.docx')
print(len(order),len(doc.tables),len(doc.inline_shapes),len(' '.join(l for l in s.splitlines() if '|' not in l and not l.startswith(('#','@'))).split()),order)
