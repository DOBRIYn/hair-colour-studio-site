# out/haare/*.png -> sites/ansatz/tex.js. Aufruf: python3 haare_pack.py
import base64,json,subprocess,tempfile,os
import numpy as np
from PIL import Image,ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); Q=D+'/out/haare/'; T={}; tmp=tempfile.mkdtemp()
def lade(k): return np.array(Image.open(Q+k+'.png').convert('RGBA')).astype(np.float32)/255
def klein(x):
    h,w=x.shape[:2]; x=np.pad(x,((0,h%2),(0,w%2),(0,0))); return (x[::2,::2]+x[1::2,::2]+x[::2,1::2]+x[1::2,1::2])/4
def fuelle(c,a):
    # Farbe über den Rand hinaus fortsetzen, damit kein Saum entsteht
    a=np.where(a>.25,a,0)[...,None]; st=[np.concatenate([c*a,a],2)]
    while min(st[-1].shape[:2])>2: st.append(klein(st[-1]))
    f=st[-1][...,:3]/np.maximum(st[-1][...,3:],1e-6)
    for s in st[-2::-1]:
        g=np.repeat(np.repeat(f,2,0),2,1)[:s.shape[0],:s.shape[1]]; w=np.clip(s[...,3:],0,1); f=np.where(w>0,s[...,:3]/np.maximum(s[...,3:],1e-6)*w+g*(1-w),g)
    return f
def web(n,x,q):
    Image.fromarray((np.clip(x,0,1)*255+.5).astype(np.uint8)).save(f'{tmp}/{n}.png'); subprocess.run(['cwebp','-quiet','-exact','-q',str(q),'-alpha_q','100',f'{tmp}/{n}.png','-o',f'{tmp}/{n}.webp'],check=True)
    b=open(f'{tmp}/{n}.webp','rb').read(); T[n]='data:image/webp;base64,'+base64.b64encode(b).decode(); print(n,len(b)//1000,'k')
for k in('k3','k5','k7','k10'): x=lade(k); web(k,fuelle(x[...,:3],x[...,3]),88)
x=lade('karte'); m=fuelle(x[...,:3],x[...,3]); web('karte',np.concatenate([m[...,:1],m[...,1:2],m[...,2:3],np.clip(m[...,:1]*46/8,0,1),lade('k5')[...,3:]],0)[...,0],86)
l=lade('leer'); s=lade('schatten'); W=np.array([.3,.59,.11],np.float32); f=np.clip((s[...,:3]@W)/np.maximum(l[...,:3]@W,.02),0,1)[...,None]
web('leer',l,88); web('schatten',np.array(Image.fromarray((f[...,0]*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)))/255,70)
open(D+'/../sites/ansatz/tex.js','w').write('window.TEX='+json.dumps(T))
