"""Tekstur PBR tileable, dijana 100% secara prosedur (tiada foto pihak ketiga)."""
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter as G
OUT=os.path.join(os.path.dirname(__file__),'..','textures'); os.makedirs(OUT,exist_ok=True)
N=512; R=np.random.default_rng(7); Y,X=np.mgrid[0:N,0:N]/N
def noise(s,seed=0):
    r=np.random.default_rng(seed).standard_normal((N,N)); g=G(r,s,mode='wrap'); return (g-g.mean())/g.std()
def fbm(seed): return sum(noise(s,seed+i)*w for i,(s,w) in enumerate([(48,.5),(16,.3),(5,.15),(1.2,.05)]))
def save(n,rgb,h=None,rough=None,k=4,metal=0):
    Image.fromarray((np.clip(rgb,0,1)*255).astype('uint8')).save(f'{OUT}/{n}_BaseColor.jpg',quality=90)
    if h is not None:
        dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k
        l=np.sqrt(dx*dx+dy*dy+1); nm=np.stack([-dx/l,dy/l,1/l],-1)
        Image.fromarray(((nm*.5+.5)*255).astype('uint8')).save(f'{OUT}/{n}_Normal.jpg',quality=92)
    if rough is not None:   # ORM: R=AO G=rough B=metal
        ro=np.clip(np.broadcast_to(rough,(N,N)),0,1); o=np.stack([np.ones((N,N)),ro,np.full((N,N),metal)],-1)
        Image.fromarray((o*255).astype('uint8')).save(f'{OUT}/{n}_ORM.jpg',quality=90)
def col(c,v): return np.array(c)[None,None]*v[...,None]
def line(t,w): d=np.abs((t+.5)%1-.5); return np.clip(1-d/w,0,1)
f=fbm(1); f2=fbm(20); fine=noise(.8,9)
# bumbung metal: rib menegak, 5 rib / tile (2 m)
rib=line(X*5,.12); st=G(noise(1,3),(60,1.0),mode='wrap'); st/=st.std()
save('RoofMetal',col([.86,.875,.89],1+.025*f+.018*st-.10*line(X*5+.13,.05)),rib*1.0,.42+.05*f,6)
save('RoofBeige',col([.70,.655,.56],1+.05*f+.03*st-.12*line(X*8+.1,.06)-.10*line(Y*4,.03)),line(X*8,.2)+.5*line(Y*4,.05),.75+.05*f,5)
save('RoofUnder',col([.36,.40,.44],1+.05*f-.25*line(X*8,.1)),line(X*8,.25),.55,6)
# panel aluminium: joint 1.5 x 1.2 m
j=np.maximum(line(X*2,.008),line(Y*2,.008)); tone=1+.012*((np.floor(X*2)+np.floor(Y*2))%2)
save('AluPanel',col([.80,.825,.86],tone+.015*f+.012*st-.38*j),-j*1.0,.36+.04*f,3)
save('Soffit',col([.62,.635,.65],1+.02*f-.22*line(X*10,.06)),-line(X*10,.08),.6,3)
save('Louvre',col([.60,.62,.64],1-.55*(Y*8%1)**2+.02*f),(1-(Y*8%1)),.5,8)
# konkrit
form=np.maximum(line(X*1,.004),line(Y*2,.006))
save('Concrete',col([.78,.775,.735],1+.045*f+.025*fine-.10*form-.06*np.clip(st-1,0,3)),.2*f+.12*fine-.6*form,.85+.05*f,2.2)
# cerucuk: 0 (bawah) .. 1 (atas) = -4 .. +4 m
z=(1-Y)*8-4; wob=.25*noise(14,31); tide=1/(1+np.exp(-(z-.9+wob)*5)); alg=np.exp(-((z-.35+wob)/.5)**2)
c=np.array([.17,.16,.12])[None,None]*(1-tide)[...,None]+np.array([.66,.65,.61])[None,None]*tide[...,None]
c=c*(1+.10*f+.09*fine)[...,None]; c=c*(1-.45*alg[...,None])+np.array([.23,.25,.13])*.45*alg[...,None]
save('Pile',c,.25*f+(1-tide)*.6*fine,.9-.25*(1-tide),2.5)
# kaca gelap kehijauan + bidai
bl=.5+.5*np.sin(Y*N*2*np.pi/16); pane=np.floor(X*4); m=np.array([.0,1,.25,0])[pane.astype(int)]
save('GlassDark',col([.075,.150,.155],1+.35*m*bl+.12*f+.25*(1-Y)),None,.07+.05*m)
# turapan bata terakota
r=np.floor(Y*16); xb=(X*8+.5*(r%2)); jb=np.maximum(line(Y*16,.06),line(xb,.035)); bid=(np.floor(xb)%8*7+r*13)%17/17
save('BrickPave',col([.60,.40,.31],.86+.24*bid+.06*f+.05*fine-.32*jb),-jb+.12*fine,.85,2.5)
a=noise(1.0,55); save('Asphalt',col([.235,.24,.245],1+.14*a+.07*f),a*.5,.93,1.6)
gx=np.maximum(line(X*4,.012),line(Y*4,.012)); save('FloorTile',col([.60,.60,.58],1+.03*f-.25*gx),-gx,.45,2)
rb=line(Y*32,.35); save('DeckRed',col([.60,.255,.20],1+.09*f+.05*fine-.10*rb),rb*.6+.1*fine,.8,2.5)
save('DeckBlack',col([.13,.135,.145],1+.12*f+.2*rb),rb,.65,3)
save('Grass',np.stack([.33+.035*f+.03*a,.42+.04*f+.035*a,.20+.02*f+.02*a],-1),a,.95,.6)
sm=line(X*2,.012); save('Fabric',col([.90,.885,.845],1+.02*f-.07*sm),-sm*.4,.62,1.5)
P=np.random.default_rng(5).random((46,2)); dd=[]
for px,py in P:
    dx=np.abs(X+.02*noise(8,61)-px); dy=np.abs(Y+.02*noise(8,62)-py); dx=np.minimum(dx,1-dx); dy=np.minimum(dy,1-dy); dd.append(np.hypot(dx,dy))
dd=np.array(dd); o=np.argsort(dd,0); d1=np.take_along_axis(dd,o[:1],0)[0]; d2=np.take_along_axis(dd,o[1:2],0)[0]; ed=np.clip((d2-d1)/.05,0,1); tn=np.random.default_rng(6).uniform(.72,1.12,46)[o[0]]
save('Rock',col([.52,.49,.45],(.25+.75*ed**.6)*tn+.05*f+.04*fine),ed**.5*2.2+.15*f+.05*fine,.95,2.2)
lf=noise(2.2,88); save('Foliage',np.stack([.205+.035*lf+.03*f,.30+.05*lf+.035*f,.13+.022*lf],-1),lf,.95,.55)
print(len(os.listdir(OUT)),'tekstur')
