"""Draws the four figures of version 3 as SVG and PNG (headless Chrome)."""
from pathlib import Path
from xml.sax.saxutils import escape
import subprocess,tempfile
from PIL import Image,ImageFont
o=Path(__file__).resolve().parents[1]/'FIGURES'
navy='#193951';blue='#1f64a0';amber='#c2631a';teal='#056b63';pale='#edf3f7';green='#e4f3ef';sand='#fcf0df';grid='#c8d3da'
parts=[]
def rect(x,y,w,h,c):parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
def label(x,y,s,w=1200,c=navy,b=False,sz=26,anchor='middle'):
 font=ImageFont.truetype('C:/Windows/Fonts/'+('arialbd' if b else 'arial')+'.ttf',sz)
 assert font.getlength(s)<=w,(s,font.getlength(s),w)
 parts.append(f'<text x="{x}" y="{y}" font-family="Arial" font-size="{sz}" font-weight="{700 if b else 400}" text-anchor="{anchor}" fill="{c}">{escape(s)}</text>')
def line(d,c=navy,arrow=True,w=3):parts.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}"'+(' marker-end="url(#end)"' if arrow else '')+'/>')
def box(x,y,w,h,head,r,fill=pale,col=blue,sz=24):
 rect(x,y,w,h,fill);rect(x,y,w,6,col);label(x+w/2,y+40,head,w-8,navy,True,26)
 for j,s in enumerate(r):label(x+w/2,y+76+j*31,s,w-8,sz=sz)
def save(n,h):
 pic=o/f'Fig{n}.svg'
 pic.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{h}" viewBox="0 0 1200 {h}"><defs><marker id="end" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="{navy}"/></marker></defs><rect width="1200" height="{h}" fill="white"/>'+''.join(parts)+'</svg>',encoding='utf8')
 parts.clear()
 with tempfile.TemporaryDirectory(dir=o,ignore_cleanup_errors=True) as tmp:
  png=pic.with_suffix('.png')
  subprocess.run([r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless','--disable-gpu','--no-first-run','--disable-background-networking','--disable-extensions','--no-default-browser-check','--hide-scrollbars','--user-data-dir='+tmp,'--force-device-scale-factor=3',f'--window-size=1200,{h}','--screenshot='+str(png),pic.as_uri()],check=True,timeout=25,stderr=subprocess.DEVNULL)
  im=Image.open(png);assert im.size==(3600,h*3),im.size
# 1 pipeline
for j,(t,q,r) in enumerate([('Data and twin','Clean, align, simulate',['Digital twin','B-spline repair','Simulator']),('Detection','Is it normal?',['Autoencoder, LSTM','Graph network','FlyHash memory']),('Diagnosis','Which fault?',['ResNet, U-Net','Random forest','Bayesian network']),('Life prediction','How long is left?',['Boosted trees','Transformer','Mamba']),('Explanation','What does it mean?',['Language model','Document search','Tools and rules'])]):
 x=244*j;f,c=(green,teal) if j%2 else (pale,blue)
 rect(x,0,224,212,f);rect(x,0,224,6,c);label(x+112,42,t,218,navy,True,26);label(x+112,78,q,218,navy,False,22)
 line(f'M{x+20} 94 H{x+204}',grid,False,2)
 for k,s in enumerate(r):label(x+112,126+k*32,s,218,navy,False,23)
 if j<4:line(f'M{x+224} 106 h17')
rect(0,232,1200,54,sand);label(600,267,'For every block: what data was used, what was held out, and what happened to the score?',1190,navy,True,25)
save(1,290)
# 2 FlyHash
for j,(t,r) in enumerate([('Input x',['Deviations of the','sensors from normal']),('Expand',['Multiply by a fixed','sparse random W']),('Compete',['Keep only the','k largest outputs']),('Look up',['How often were these','positions used before?'])]):
 x=306*j;box(x,0,282,144,t,r,green if j%2 else pale,teal if j%2 else blue)
 if j<3:line(f'M{x+282} 72 h21')
line('M1059 144 V176')
rect(0,180,588,60,sand);label(294,219,'Often used: familiar, low novelty score',580,navy,True,25)
rect(612,180,588,60,sand);label(906,219,'Rarely used: new pattern, high score',580,navy,True,25)
save(2,244)
# 3 persistence (Sezgin, Table 9)
label(0,35,'Threshold / wait',265,navy,True,26,'start')
for j,(name,vals,cap) in enumerate([('False alarms per hour',['66.00','8.17','4.40'],70),('Flights detected (%)',['87.2','82.8','72.2'],100),('Median delay (s)',['0.72','3.38','6.05'],7)]):
 x=284+j*310;label(x+103,35,name,300,navy,True,25)
 for k in (0,.5,1):
  xx=x+202*k;line(f'M{xx} 82 V266',grid,False,2);label(xx,72,f'{cap*k:g}',66,navy,False,23)
 for z,val in enumerate(vals):
  y=101+z*63;rect(x,y,202*float(val)/cap,24,blue);label(x+212,y+21,val,90,navy,True,25,'start')
for z,t in enumerate(['0.990 / 0 s','0.990 / 0.5 s','0.995 / 2 s']):label(0,121+63*z,t,255,navy,False,26,'start')
save(3,274)
# 4 easier against harder test
rows=[('Yan [10]','F1, simulated to airline data',.994,.855),('Phoulady [16]','F1, time points to events',.933,.689),('Mudasir [9]','F1, after fault to full runs',.923,.877),('Xie [20]','F1, all questions to new faults',.848,.815),('Sezgin [8]','Detection, new flights to new sessions',.828,.711),('Fahim [19]','Accuracy, known to unseen speed',.673,.433)]
x0,w0=560,560;X=lambda v:x0+(v-.4)/.6*w0
parts.append(f'<circle cx="572" cy="22" r="10" fill="{blue}"/>');label(592,31,'Easier test',200,navy,False,24,'start')
rect(762,12,20,20,amber);label(792,31,'Harder test',200,navy,False,24,'start')
for v in (.4,.6,.8,1):line(f'M{X(v)} 84 V{104+len(rows)*62-14}',grid,False,2);label(X(v),74,f'{v:.1f}',60,navy,False,23)
import re,sys
sys.path.insert(0,str(Path(__file__).parent))
num=NUM if 'NUM' in globals() else {}
s=(Path(__file__).parent/'body.txt').read_text(encoding='utf-8');order=[]
for m in re.finditer(r'\[(\d+)(?=,|\])',s):
 if int(m[1]) not in order:order.append(int(m[1]))
for j,(n,d,a,b) in enumerate(rows):
 y=116+j*62;n=re.sub(r'\[(\d+)\]',lambda m:f'[{order.index(int(m[1]))+1}]',n)
 label(0,y+1,n,300,navy,True,25,'start');label(0,y+27,d,500,navy,False,22,'start')
 line(f'M{X(b)} {y} H{X(a)}','#8ea3b0',False,4)
 parts.append(f'<circle cx="{X(a)}" cy="{y}" r="10" fill="{blue}" stroke="white" stroke-width="2"/>');rect(X(b)-10,y-10,20,20,amber)
 rect(X(a)+14,y-12,72,24,'white');label(X(a)+18,y+8,f'{a:.3f}',80,navy,False,22,'start');rect(X(b)-86,y-12,72,24,'white');label(X(b)-18,y+8,f'{b:.3f}',80,navy,False,22,'end')
save(4,104+len(rows)*62)
