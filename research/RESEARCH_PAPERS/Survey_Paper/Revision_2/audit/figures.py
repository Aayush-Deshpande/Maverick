from pathlib import Path
from xml.sax.saxutils import escape
import subprocess,tempfile
from PIL import Image,ImageFont
o=Path(__file__).resolve().parents[1]/'FIGURES'
navy='#193951'; teal='#056b63'; blue='#245a81';amber='#884510';pale='#edf3f7';green='#e4f3ef';sand='#fcf0df'
parts=[]
def rect(x,y,w,h,c):parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>')
def label(x,y,s,w=1200,c=navy,b=False,sz=28,anchor='middle'):
 font=ImageFont.truetype('C:/Windows/Fonts/'+('arialbd' if b else 'arial')+'.ttf',sz)
 assert font.getlength(s)<=w,(s,font.getlength(s),w)
 parts.append(f'<text x="{x}" y="{y}" font-family="Arial" font-size="{sz}" font-weight="{700 if b else 400}" text-anchor="{anchor}" fill="{c}">{escape(s)}</text>')
def line(d,c=navy,arrow=True):parts.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="3"'+(' marker-end="url(#end)"' if arrow else '')+'/>')
def box(x,y,w,h,head,r,fill=pale,col=blue):
 rect(x,y,w,h,fill);rect(x,y,w,6,col);label(x+w/2,y+40,head,w-10,col,True)
 for j,s in enumerate(r):label(x+w/2,y+78+j*34,s,w-10)
def save(n,h):
 pic=o/f'Fig{n}.svg'
 pic.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{h}" viewBox="0 0 1200 {h}"><defs><marker id="end" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="{navy}"/></marker></defs><rect width="1200" height="{h}" fill="white"/>'+''.join(parts)+'</svg>',encoding='utf8')
 parts.clear()
 with tempfile.TemporaryDirectory(dir=o,ignore_cleanup_errors=True) as tmp:
  png=pic.with_suffix('.png')
  subprocess.run([r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless','--disable-gpu','--no-first-run','--disable-background-networking','--disable-extensions','--no-default-browser-check','--hide-scrollbars','--user-data-dir='+tmp,'--force-device-scale-factor=3',f'--window-size=1200,{h}','--screenshot='+str(png),pic.as_uri()],check=True,timeout=25,stderr=subprocess.DEVNULL)
  im=Image.open(png);assert im.size==(3600,h*3),im.size
  im.resize((860,round(h*860/1200)),Image.Resampling.LANCZOS).save(o.parent/'audit'/f'preview{n}.png')
for j,(title,detail,check) in enumerate([('Twin state','Align telemetry','Input validity'),('Detection','Score residuals','False alarms'),('Diagnosis','Rank causes','Unknown faults'),('Prognostics','Estimate life','Uncertainty'),('AI assistant','Check claims','Source match')]):
 x=244*j
 box(x,66,224,142,title,[detail,check],green if j%2 else pale,teal if j%2 else blue)
 if j<4:line(f'M{x+224} 135 h18')
rect(0,0,1200,52,navy);label(600,36,'Data and evidence    /    Flight records, sensor quality, estimates and simulated cases',1190,'white',True,25)
rect(0,228,1200,64,green);label(600,269,'Human review    /    Inspect the evidence, request a check or choose an action',1190,teal,True,27)
rect(0,304,1200,60,pale);label(600,344,'Validation    /    Replay the flight, hold out engines and compare operator decisions',1190,navy,True,26)
save(1,368)
box(0,79,305,135,'Incoming record',['Temperature absent','Time recorded'])
box(370,0,440,134,'Observation history',['Keep the gap and the time','of the last valid reading'])
box(370,158,440,134,'Model estimate',['Infer from other channels','Mark as estimated'],green,teal)
box(876,0,324,134,'Sensor diagnosis',['Check for dropout','or a stale signal'])
box(876,158,324,134,'Health prediction',['Use the estimate only','if the model allows it'],green,teal)
line('M305 146 H337 V67 H364');line('M337 146 V225 H364');line('M810 67 H870');line('M810 225 H870')
save(2,295)
label(0,35,'Quantile / hold',265,navy,True,28,'start')
for j,(name,vals,cap,c) in enumerate([('False events/h',['66.00','8.17','4.40'],70,blue),('Detection (%)',['87.2','82.8','72.2'],100,teal),('Median delay (s)',['0.72','3.38','6.05'],7,amber)]):
 x=284+j*310;label(x+103,35,name,278,c,True)
 for k in (0,.5,1):
  xx=x+202*k;line(f'M{xx} 82 V266','#bdcbd1',False);label(xx,72,f'{cap*k:g}',66,navy,False,25)
 for z,val in enumerate(vals):
  y=101+z*63;rect(x,y,202*float(val)/cap,24,c);label(x+217,y+23,val,86,navy,True,27,'start')
for z,t in enumerate(['0.990 / 0.0 s','0.990 / 0.5 s','0.995 / 2.0 s']):label(0,124+63*z,t,255,navy,True,28,'start')
save(3,274)
box(0,0,542,134,'What the model predicts',['Relative life percentage based on','the order of engine starts'])
box(658,0,542,134,'What the planner needs',['Time available under the planned','load, including a reserve'],green,teal)
line('M271 134 V171');line('M929 134 V171')
rect(0,176,1200,92,sand);label(600,211,'Can the percentage be related to time under the expected load?',1190,amber,True)
label(600,250,'Without a validated conversion, the forecast cannot establish a time margin.',1190)
save(4,272)
label(600,32,'Claim under review: Oil temperature exceeded the applicable limit.',1198,navy,True)
for j,(title,r,f) in enumerate([('Identify the reading',['Correct engine, oil','channel and time?'],'Request the right record'),('Check the limit',['Correct manual revision,','units and operating state?'],'Verify the applicable limit'),('Test the comparison',['Does the reading actually','exceed that limit?'],'Correct the statement')]):
 x=418*j;box(x,65,364,133,title,r);line(f'M{x+182} 198 v49');label(x+218,233,'No',60,amber,True,25);rect(x,253,364,63,sand);label(x+182,294,f,356,amber,False,27)
 if j<2:line(f'M{x+364} 128 h49');label(x+391,108,'Yes',51,navy,False,24)
rect(0,337,1200,60,green);label(600,377,'All checks pass: report the exceedance and leave the cause open for diagnosis.',1190,teal,True)
save(5,400)
