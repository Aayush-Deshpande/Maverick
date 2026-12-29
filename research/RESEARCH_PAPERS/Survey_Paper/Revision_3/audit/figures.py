"""Draws the ten figures of version 3 as SVG and PNG (headless Chrome)."""
from pathlib import Path
from xml.sax.saxutils import escape
import subprocess,tempfile
from PIL import Image,ImageFont
o=Path(__file__).resolve().parents[1]/'FIGURES'
navy='#193951';blue='#1f64a0';amber='#c2631a';teal='#056b63';pale='#edf3f7';green='#e4f3ef';sand='#fcf0df';grid='#c8d3da'
parts=[]
def rect(x,y,w,h,c):parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
def label(x,y,s,w=1200,c=navy,b=False,sz=26,anchor='middle'):
 sz=max(sz,22)                       # 22 px of 1200 print at 8 pt on a 6.21 inch wide figure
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
import re
s=(Path(__file__).parent/'body.txt').read_text(encoding='utf-8');order=[]
for m in re.finditer(r'\[(\d+)(?=,|\])',s):
 if int(m[1]) not in order:order.append(int(m[1]))
ref=lambda i:order.index(i)+1
# 1 taxonomy of the survey
A=[('Telemetry and data',['Can the reading','be trusted?']),('Digital twin and state',['What should the','engine be doing?']),('Anomaly detection',['Does the deviation','matter?']),('Fault diagnosis',['What is the','likely cause?'])]
B=[('Prognostics',['How will the condition','develop?']),('Maintenance decision',['What does it mean for the','mission and the workshop?']),('Operator interface, assistant',['How is the result explained','and questioned?'])]
for j,(h,r) in enumerate(A):
 x=306*j;box(x,0,282,124,h,r)
 if j<3:line(f'M{x+282} 62 h21')
line('M1059 124 V148 H192 V169')
for j,(h,r) in enumerate(B):
 x=408*j;box(x,174,384,124,h,r,green,teal)
 if j<2:line(f'M{x+384} 236 h21')
rect(0,318,1200,84,sand);label(600,351,'End-to-end trustworthiness',1190,navy,True,26);label(600,385,'Data quality, uncertainty, calibration, unknown cases and tests on independent flights and engines',1190,navy,False,24)
save(1,404)
# 2 evidence map
cols=['UAV engine on','UAV flights and','Aircraft engines','Simulated','Other machines'];cols2=['a test stand','UAV records','(real or modelled)','turbofans','and processes']
rows=[('Telemetry, twin',[[],[1,3],[],[28],[]]),('Anomaly detection',[[],[8],[5,6,7,10],[],[9,33,41]]),('Fault diagnosis',[[12],[14],[13,15,16],[],[40,42]]),('Life prediction',[[29],[],[],[4,25,26,27,43,44],[]]),('Assistance',[[],[20],[],[],[2,18,19,22,23,24]])]
assert sum(len(c) for _,r in rows for c in r)==32
x0,cw,y0,rh=212,197.5,92,100;shade=['#ffffff','#e6eff6','#d3e3ef','#bfd6e8','#abc9e0','#98bcd9','#86b0d2']
for k,c in enumerate(cols):label(x0+cw*k+cw/2,28,c,cw-4,navy,True,21);label(x0+cw*k+cw/2,54,cols2[k],cw-4,navy,False,20)
line(f'M{x0+10} 72 H{x0+5*cw-10}',navy,True,2)
for j,(n,r) in enumerate(rows):
 y=y0+j*rh;label(0,y+rh/2+7,n,210,navy,True,22,'start')
 for k,c in enumerate(r):
  X0=x0+cw*k+3;rect(X0,y+3,cw-6,rh-6,shade[len(c)])
  if not c:
   parts.append(f'<rect x="{X0}" y="{y+3}" width="{cw-6}" height="{rh-6}" fill="none" stroke="#b9c6ce" stroke-width="2" stroke-dasharray="6 5"/>');label(X0+cw/2-3,y+rh/2+7,'no study',180,'#5d6f7b',False,22);continue
  label(X0+cw/2-3,y+(34 if len(c)>3 else 44),str(len(c)),100,navy,True,28)
  v=sorted(map(ref,c));txt=[', '.join(f'[{i}]' for i in v[:3]),', '.join(f'[{i}]' for i in v[3:])]
  for q,w in enumerate(z for z in txt if z):label(X0+cw/2-3,y+(60 if len(c)>3 else 74)+q*24,w,cw-10,navy,False,18)
label(x0+10,y0+5*rh+26,'Close to our application',500,navy,False,20,'start');label(x0+5*cw-10,y0+5*rh+26,'Far from our application',500,navy,False,20,'end')
save(2,y0+5*rh+36)
# 3 missing reading
box(0,79,305,135,'Incoming record',['Temperature absent','Time recorded'])
box(370,0,440,134,'Observation history',['Keep the gap and the time','of the last valid reading'])
box(370,158,440,134,'Model estimate',['Infer from other channels','Mark as estimated'],green,teal)
box(876,0,324,134,'Fault diagnosis',['Check for dropout','or a stale signal'])
box(876,158,324,134,'Health prediction',['Use the estimate only','if the model allows it'],green,teal)
line('M305 146 H337 V67 H364');line('M337 146 V225 H364');line('M810 67 H870');line('M810 225 H870')
save(3,295)
# 4 FlyHash
for j,(t,r) in enumerate([('Residuals r',['Deviations from','expected behaviour']),('Expand',['Multiply by a fixed','sparse random W']),('Compete',['Keep only the','k largest outputs']),('Look up',['How often were these','positions used before?'])]):
 x=306*j;box(x,0,282,144,t,r,green if j%2 else pale,teal if j%2 else blue)
 if j<3:line(f'M{x+282} 72 h21')
line('M1059 144 V176')
rect(0,180,588,60,sand);label(294,219,'Often used: familiar, low novelty score',580,navy,True,25)
rect(612,180,588,60,sand);label(906,219,'Rarely used: new pattern, high score',580,navy,True,25)
save(4,244)
# 5 persistence (Sezgin, Table 9)
label(0,35,'Threshold / wait',265,navy,True,26,'start')
for j,(name,vals,cap) in enumerate([('False alarms per hour',['66.00','8.17','4.40'],70),('Flights detected (%)',['87.2','82.8','72.2'],100),('Median delay (s)',['0.72','3.38','6.05'],7)]):
 x=284+j*310;label(x+103,35,name,300,navy,True,25)
 for k in (0,.5,1):
  xx=x+202*k;line(f'M{xx} 82 V266',grid,False,2);label(xx,72,f'{cap*k:g}',66,navy,False,23)
 for z,val in enumerate(vals):
  y=101+z*63;rect(x,y,202*float(val)/cap,24,blue);label(x+212,y+21,val,90,navy,True,25,'start')
for z,t in enumerate(['0.990 / 0 s','0.990 / 0.5 s','0.995 / 2 s']):label(0,121+63*z,t,255,navy,False,26,'start')
save(5,274)
# 6 simulation to real engine
for k in (0,25,50,75,100):
 xx=470+6.2*k;line(f'M{xx} 40 V226',grid,False,2);label(xx,28,f'{k}%',80,navy,False,24)
for j,(n,d,v) in enumerate([('Simulated faults only','no adaptation',58),('Simulated faults','normalization and noise',92),('Simulated faults and','healthy real recordings',100)]):
 y=52+j*62;label(0,y+18,n,450,navy,True,25,'start');label(0,y+44,d,450,navy,False,23,'start')
 rect(470,y+4,6.2*v,34,blue);label(470+6.2*v+10,y+30,f'{v}%',90,navy,True,25,'start')
line('M780 40 V226',amber,False,3);label(788,252,'guessing',200,navy,False,23,'start')
save(6,262)
# 7 one model, two tests
for k in (0,25,50,75,100):
 xx=470+6.4*k;line(f'M{xx} 40 V170',grid,False,2);label(xx,28,str(k),80,navy,False,24)
for j,(n,d,v) in enumerate([('Official split','',5.0),('Separation in time','gap between training and test',85.1)]):
 y=52+j*60;label(0,y+(28 if not d else 18),n,450,navy,True,25,'start')
 if d:label(0,y+44,d,450,navy,False,23,'start')
 rect(470,y+4,6.4*v,34,blue);label(470+6.4*v+10,y+30,f'{v:.1f}',90,navy,True,25,'start')
parts.append(f'<path d="M{470+6.4*57.4} 40 V170" stroke="{amber}" stroke-width="4" stroke-dasharray="10 7" fill="none"/>');label(470+6.4*57.4,196,'constant guess 57.4',320,navy,False,24)
label(0,28,'Mean absolute error (flights)',440,navy,False,23,'start')
save(7,206)
# 8 forecast and planning
box(0,0,542,134,'What the model predicts',['Relative life percentage based on','the order of engine starts'])
box(658,0,542,134,'What the planner needs',['Time available under the planned','load, including a reserve'],green,teal)
line('M271 134 V171');line('M929 134 V171')
rect(0,176,1200,92,sand);label(600,211,'Can the percentage be related to time under the expected load?',1190,navy,True)
label(600,250,'Without a validated conversion, the forecast cannot establish a time margin.',1190,sz=25)
save(8,272)
# 9 claim check
label(600,32,'Claim under review: the exhaust temperature exceeded the applicable limit.',1198,navy,True)
for j,(title,r,f) in enumerate([('Identify the reading',['Correct engine, cylinder','and time?'],'Request the right record'),('Check the limit',['Correct manual, engine','variant and unit?'],'Find the applicable limit'),('Test the comparison',['Does the reading really','exceed the limit?'],'Correct the statement')]):
 x=418*j;box(x,65,364,133,title,r);line(f'M{x+182} 198 v49');label(x+218,233,'No',60,navy,True,24);rect(x,253,364,60,sand);label(x+182,292,f,356,navy,False,25)
 if j<2:line(f'M{x+364} 128 h49');label(x+391,108,'Yes',51,navy,False,23)
rect(0,334,1200,60,green);label(600,373,'All checks passed: report the exceedance and leave the cause open for diagnosis.',1190,navy,True,25)
save(9,398)
# 10 easier against harder test
rows=[('Yan [10]','F1, simulated to airline data',.994,.855),('Phoulady [16]','F1, time points to events',.933,.689),('Mudasir [9]','F1, after fault to full runs',.923,.877),('Xie [20]','F1, all questions to new faults',.848,.815),('Sezgin [8]','Detection, new flights to new sessions',.828,.711),('Fahim [19]','Accuracy, known to unseen speed',.673,.433)]
x0,w0=560,560;X=lambda v:x0+(v-.4)/.6*w0
parts.append(f'<circle cx="572" cy="22" r="10" fill="{blue}"/>');label(592,31,'Easier test',200,navy,False,24,'start')
rect(762,12,20,20,amber);label(792,31,'Harder test',200,navy,False,24,'start')
for v in (.4,.6,.8,1):line(f'M{X(v)} 84 V{104+len(rows)*62-14}',grid,False,2);label(X(v),74,f'{v:.1f}',60,navy,False,23)
for j,(n,d,a,b) in enumerate(rows):
 y=116+j*62;n=re.sub(r'\[(\d+)\]',lambda m:f'[{order.index(int(m[1]))+1}]',n)
 label(0,y+1,n,300,navy,True,25,'start');label(0,y+27,d,500,navy,False,22,'start')
 line(f'M{X(b)} {y} H{X(a)}','#8ea3b0',False,4)
 parts.append(f'<circle cx="{X(a)}" cy="{y}" r="10" fill="{blue}" stroke="white" stroke-width="2"/>');rect(X(b)-10,y-10,20,20,amber)
 rect(X(a)+14,y-12,72,24,'white');label(X(a)+18,y+8,f'{a:.3f}',80,navy,False,22,'start');rect(X(b)-86,y-12,72,24,'white');label(X(b)-18,y+8,f'{b:.3f}',80,navy,False,22,'end')
save(10,104+len(rows)*62)
