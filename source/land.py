"""Jetty Point, kanopi tensil, tapak, jalan, prop dan feri."""
import core, json, random; from core import *; from terminal import DK, facade
from piers import rng, sign
G=DK
def lens(v,off=0):   # lengkung bangunan kanta (kaunter tiket): u barat, u timur pada v
    t=(v+15.5)/42; return 191+8.5*abs(t)**2.0+off, 220-8*abs(t)**2.2-off
def hip(m,u0,u1,v0,v1,z,rise,mt='KJ_RoofBeige',wall=1.2):
    m.box(u0+.8,u1-.8,v0+.8,v1-.8,z-wall,z,'KJ_Wall',skip='bt'); w=min(u1-u0,v1-v0)/2; long=u1-u0>v1-v0
    a,b=((u0+w*.75,(v0+v1)/2,z+rise),(u1-w*.75,(v0+v1)/2,z+rise)) if long else(((u0+u1)/2,v0+w*.75,z+rise),((u0+u1)/2,v1-w*.75,z+rise))
    c=[(u0,v0,z),(u1,v0,z),(u1,v1,z),(u0,v1,z)]
    F=[[c[0],c[1],b,a],[c[1],c[2],b],[c[2],c[3],a,b],[c[3],c[0],a]] if long else [[c[0],c[1],a],[c[1],c[2],b,a],[c[2],c[3],b],[c[3],c[0],a,b]]
    for f in F: m.up(f,mt)
    m.up(c,'KJ_Soffit',True); m.beam(a,b,.4,.15,'KJ_WhiteSteel',caps=True)
def tens(m,p0,p1,dep,n,z,amp=1.7,out=0,mast=True):
    """Kanopi tensil: membran bergelombang dari p0->p1, unjur ke kanan arah jalan sejauh dep."""
    f=Fr(p0,p1); w=f.L/n; ns,nt=((8,6),(4,3),(2,1))[core.D]
    def pt(i,a,b):
        s=2*a-1; e=abs(s)**1.5; sc=1-.22*(1-s*s) if b>.5 else 1; bb=b*(sc if b>.99 else 1-(1-sc)*b)
        zz=z+amp*e*(1-.35*b)-.9*b*(1-e)+.35*math.sin(b*math.pi)*(1-e)*-1; return f((i+a)*w,out+dep*bb,zz)
    for i in range(n):
        for a in range(ns):
            for b in range(nt):
                q=[pt(i,(a+x)/ns,(b+y)/nt) for x,y in((0,0),(1,0),(1,1),(0,1))]; m.up(q[:3],'KJ_Fabric'); m.up([q[0],q[2],q[3]],'KJ_Fabric')
        m.chex([f(i*w,out,z-.2),f((i+1)*w,out,z-.2),f((i+1)*w,out+dep*.9,z-.2),f(i*w,out+dep*.9,z-.2)],[f(i*w,out,z+amp),f((i+1)*w,out,z+amp),f((i+1)*w,out+dep*.9,z+amp),f(i*w,out+dep*.9,z+amp)])
    if core.D>1: return
    for i in range(n+1):
        s=min(max(i*w,.1),f.L-.1); top=f(s,out-1.2,z+amp+2.6)
        if mast: m.cyl(f(s,out-1.2,G+5.5),top,.2,'KJ_WhitePaint',10,r2=.14)
        m.cyl(f(s,out-1.2,z+amp+.2),f(s,out+dep*.96,z+amp*.66+.1),.13,'KJ_WhitePaint',8,r2=.09)
        if core.D==0: m.cyl(top,f(s,out+dep*.94,z+amp*.66+.15),.025,'KJ_Steel',5,caps=''); m.cyl(top,(top[0],top[1],top[2]+1.6),.03,'KJ_WhitePaint',5)
def cone(m,u,v,r,z,h):
    n=(20,12,8)[core.D]; k=(5,3,2)[core.D]; q=lambda i,j:(u+r*(1-j/k)**1.0*(1-.12*math.cos(4*2*math.pi*i/n)*(1-j/k))*math.cos(2*math.pi*i/n)+0,v+r*(1-j/k)*(1-.12*math.cos(4*2*math.pi*i/n)*(1-j/k))*math.sin(2*math.pi*i/n),z+h*(j/k)**2.1)
    for i in range(n):
        for j in range(k): p=[q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1)]; m.up(p if j<k-1 else p[:3],'KJ_Fabric')
    m.cyl((u,v,G),(u,v,z+h+2.2),.2,'KJ_WhitePaint',10,r2=.1); m.cbox(u-.2,u+.2,v-.2,v+.2,G,z+h)
    if core.D<2:
        t=(u,v,z+h+2.1); m.face([t,(u,v,z+h+.7),(u+.9,v+.7,z+h+1.0)],'KJ_Fabric')
        for i in range(4): a=math.pi/4+i*math.pi/2; e=(u+r*1.02*math.cos(a),v+r*1.02*math.sin(a)); m.cyl((*e,G),(*e,z+.1),.09,'KJ_WhitePaint',8)
def mall():
    m=M('SM_KJ_JettyPoint',(140,-5,G),'Jetty Point'); H=6.2; T=G+H
    F=[(103,43.5),(149,43.5),(178,32.5),(170,4),(168,-8),(168,-24),(172,-32),(180.5,-55.5),(103,-59),(103,-32),(102.6,-10),(103,10)]
    m.prism(F,T-.05,T+.75,'KJ_AluPanel','KJ_Grey',bottom=True,mb='KJ_Soffit')
    import mathutils
    cx,cy=138,-8; I=[(u+(cx-u)*.035,v+(cy-v)*.05) for u,v in F]
    # unit kedai berwarna (utara) ikut foto: oren, putih, lime, kuning, merah, oren
    def shop(p0,p1,cols,seg=None):
        f=Fr(p1,p0); cols=cols[::-1]; w=f.L/len(cols); q=[f(0,0,0),f(f.L,0,0),f(f.L,-.4,0),f(0,-.4,0)]; m.chex([(a,b,G) for a,b,_ in q],[(a,b,T) for a,b,_ in q])
        for i,c in enumerate(cols):
            a,b=i*w,(i+1)*w; r=f((a+b)/2,-9,G+3)
            m.face([f(a,0,G+3),f(b,0,G+3),f(b,0,T),f(a,0,T)],c,r); m.face([f(a,-.5,G),f(b,-.5,G),f(b,-.5,G+3),f(a,-.5,G+3)],'KJ_Glass',r); m.face([f(a,-.5,G+3),f(b,-.5,G+3),f(b,0,G+3),f(a,0,G+3)],'KJ_Soffit',f((a+b)/2,0,G+9))
            f.box(m,a-.3,a+.3,-.5,.12,G,T,'KJ_Wall',skip='b')
            if core.D==0:
                for j in range(1,5): s=a+w*j/5; f.box(m,s-.03,s+.03,-.5,-.42,G,G+3,'KJ_RailBronze',skip='bt0')
                f.box(m,a+.3,b-.3,-.5,-.35,G,G+.35,'KJ_Black',skip='b0')
        f.box(m,f.L-.3,f.L+.3,-.5,.12,G,T,'KJ_Wall',skip='b'); return f,w
    def lab(f,s,z,t,sz,mt='KJ_SignWhite'): m.text(t,'cabin',sz,f(f.L-s,.06,z),f.d,(0,0,1),mt,.05)
    # sisi luar di sebelah kanan arah jalan => lilitan ikut arah jam
    J=I
    f,w=shop(J[0],J[1],['KJ_Orange','KJ_Wall','KJ_Wall','KJ_Lime','KJ_Yellow','KJ_Red','KJ_Orange'])
    for i,t in((1,'BEBAS CUKAI'),(4,'MEDAN'),(5,'SELERA'),(6,'CAFE')): lab(f,(i+.5)*w,G+4.1,t,.95,'KJ_SignWhite')
    f,w=shop(J[1],J[2],['KJ_Wall','KJ_Black','KJ_Wall','KJ_Grey','KJ_Wall']); lab(f,1.5*w,G+4.2,'BUTIK',.9)
    f,w=shop(J[2],J[3],['KJ_Wall','KJ_Red','KJ_Wall','KJ_BoardGreen','KJ_Wall']); lab(f,1.5*w,G+4.2,'RESTORAN',.8); lab(f,3.5*w,G+4.2,'KOPI',.9)
    f,w=shop(J[3],J[4],['KJ_Wall','KJ_Wall']); f,w=shop(J[4],J[5],['KJ_AluPanel']*3); lab(f,1.5*w,G+3.9,'JETTY POINT',1.0,'KJ_SignBlue'); lab(f,.5*w,G+4,'MASUK',.6,'KJ_SignBlue')
    f,w=shop(J[5],J[6],['KJ_Wall']); f,w=shop(J[6],J[7],['KJ_BoardBlue','KJ_Wall','KJ_Orange','KJ_Wall']); lab(f,.5*w,G+4.2,'FARMASI',.8)
    shop(J[7],J[8],['KJ_Wall','KJ_Grey','KJ_Wall','KJ_Wall','KJ_Grey','KJ_Wall','KJ_Wall','KJ_Wall','KJ_Grey','KJ_Wall'])
    for a,b in((8,9),(9,10),(10,11),(11,0)): shop(J[a],J[b],['KJ_Wall']*max(1,int(abs(J[a][1]-J[b][1])/9)))
    # bumbung atas: hip krim, kaca teal, plant
    Z=T+2.0
    hip(m,110,158,-26.5,-9,Z+.4,3.4); hip(m,103.5,121,-10,17,Z,3.2); hip(m,103.5,121,-47,-26,Z,3.2); hip(m,119,143,-10,6,Z-.4,2.6); hip(m,119,143,-37,-25.5,Z-.4,2.4); hip(m,140,158,-28,-2,Z+1.0,2.8)
    for a,b,c,d in((130,156,0,13.5),(127,157,-45,-31)): m.sheet([(a,c,T+1.2),(b,c,T+1.2),(b,d,T+2.2),(a,d,T+2.2)],'KJ_GlassTeal','KJ_GlassTeal',.12,'KJ_WhiteSteel')
    if core.D<2:
        for u in range(118,146,7): m.box(u,u+3,33,35.5,T+.7,T+2.1,'KJ_WhiteSteel','KJ_Grey')
        m.box(121,141,17.3,19.2,T+.7,T+2.2,'KJ_Louvre','KJ_Grey'); m.box(122,125.5,-45,-39,T+.7,T+3.4,'KJ_Grey')
        for i in range(5): m.box(162,166,-27+i*4.6,-24+i*4.6,T+.7,T+1.9,'KJ_WhiteSteel','KJ_Grey')
    # ---- kanopi tensil
    tens(m,(151,43.5),(101,43.5),6.0,8,T+2.2); tens(m,(179.5,31.5),(149,42.5),3.2,6,T+.8,1.0); tens(m,(168,3),(176,31),6.5,5,T+1.0,1.3); tens(m,(179,-56),(170.5,-33),6.0,4,T+.6,1.3)
    return m
def lensb():
    m=M('SM_KJ_KaunterTiket',(205.5,-15.5,G),'Jetty Point'); N=(16,10,6)[core.D]; vs=[-57.5+84*i/N for i in range(N+1)]; zr=lambda u,v:G+4.9+.9*(1-((v+15.5)/46)**2)
    for a,b in zip(vs,vs[1:]):
        (w0,e0),(w1,e1)=lens(a),lens(b); q=[(w0,a),(e0,a),(e1,b),(w1,b)]; top=[(u,v,zr(u,v)) for u,v in q]; m.up(top,'KJ_RoofMetal'); m.up([(u,v,z-.55) for u,v,z in top],'KJ_Soffit',True); m.chex([(u,v,z-.5) for u,v,z in top],top)
        for i,j in((0,3),(1,2)): m.cyl((top[i][0],top[i][1],top[i][2]-.27),(top[j][0],top[j][1],top[j][2]-.27),.3,'KJ_AluPanel',10,caps='tb')
    for v in(vs[0],vs[-1]): w,e=lens(v); m.cyl((w,v,zr(w,v)-.27),(e,v,zr(e,v)-.27),.3,'KJ_AluPanel',10,caps='tb')
    m.beam((205.6,-57,G+5.05),(205.6,26,G+5.05),.3,.3,'KJ_Grey') if core.D==0 else None
    boards=['TIKET FERI','KUALA PERLIS','KUALA KEDAH','PULAU PAYAR','PAKEJ PULAU','SEWA KERETA','TEKSI','HOTEL','TUKARAN WANG','PELANCONGAN']; k=0
    # dua blok: utara & selatan laluan tengah (v -21..-9.5)
    for lo,hi in((-54,-21),(-9.5,23)):
        n=max(2,round((hi-lo)/4.1)); V_=[lo+(hi-lo)*i/n for i in range(n+1)]
        W_=[(lens(v,3.4)[0],v) for v in V_]; E_=[(lens(v,3.6)[1],v) for v in V_]
        poly=W_+E_[::-1]; m.col.append([(*p,G) for p in(W_[0],E_[0],E_[-1],W_[-1])]+[(*p,G+4.6) for p in(W_[0],E_[0],E_[-1],W_[-1])])
        for path,win in((W_,1),(E_[::-1],1),([W_[-1],E_[-1]],0),([E_[0],W_[0]],0)):
            for a,b in zip(path,path[1:]):
                f=Fr(a,b)
                if (V((*a,0))+f.n-V((205,sum(v for _,v in path)/len(path),0))).length<(V((*a,0))-V((205,sum(v for _,v in path)/len(path),0))).length: f=Fr(b,a)
                L=f.L; r=f(L/2,-4,G+2); P=lambda z0,z1,mt,o=0:m.face([f(0,o,z0),f(L,o,z0),f(L,o,z1),f(0,o,z1)],mt,r)
                if not win: P(G,G+5.4,'KJ_Wall'); continue
                P(G,G+.35,'KJ_Grey'); P(G+.35,G+.6,'KJ_Orange'); P(G+.6,G+.85,'KJ_Grey'); P(G+.85,G+1.1,'KJ_Orange'); P(G+1.1,G+2.6,'KJ_Glass',-.05); P(G+2.6,G+5.5,'KJ_Wall')
                if core.D<2:
                    f.box(m,.1,L-.1,0,.55,G+1.02,G+1.1,'KJ_Steel'); f.box(m,.12,L-.12,0,.12,G+2.75,G+3.45,'KJ_WhitePaint'); f.box(m,-.12,.12,-.05,.14,G,G+3.5,'KJ_Wall',skip='b0')
                if core.D==0: m.text(boards[k%len(boards)],'cabin',.36,f(L/2,.125,G+2.97),f.d,(0,0,1),('KJ_SignBlue','KJ_BoardGreen','KJ_Red')[k%3],.01); k+=1
    for v in(-19.5,-11):
        for u in(195,205.5,216): m.cyl((u,v,G),(u,v,G+5.1),.24,'KJ_WhitePaint',12,caps=''); m.cbox(u-.24,u+.24,v-.24,v+.24,G,G+5)
    if core.D==0:
        for v in rng(-48,17,6.5):
            for u in(lens(v,1.7)): m.cyl((u,v,zr(u,v)-.6),(u,v,zr(u,v)-.54),.14,'KJ_Lamp',8,caps='b')
    # papan tanda skrip biru (muka timur, menghadap parkir)
    m.text('Jetty Point','yellowtail',3.1,(216.5,-38,G+6.3),(0,1,0),(0,0,1),'KJ_SignBlue',.12)
    for v in(-43,-38,-33): m.beam((216.3,v,G+5.2),(216.3,v,G+7.6),.08,.08,'KJ_WhiteSteel')
    m.beam((216.3,-44,G+6.7),(216.3,-32,G+6.7),.08,.08,'KJ_WhiteSteel')
    # kanopi kon di pintu masuk + laluan bertutup parkir
    cone(m,180,-15.5,6.6,G+5.4,4.2); cone(m,190.5,-15.5,5.8,G+6.0,3.6)
    return m
def walkway():
    m=M('SM_KJ_LaluanParkir',(247,-16.5,G),'Jetty Point'); n=8; w=60/n; ns,nt=((8,8),(4,4),(2,2))[core.D]
    for i in range(n):
        def pt(a,b): s=2*a-1; t=2*b-1; sc=1-.10*(1-s*s)*abs(t); return(217+(i+a)*w,-16.5+4.6*t*sc,G+3.6+1.5*abs(t)**1.4*(.55+.45*s*s)+.3*s*s)
        for a in range(ns):
            for b in range(nt): q=[pt((a+x)/ns,(b+y)/nt) for x,y in((0,0),(1,0),(1,1),(0,1))]; m.up(q[:3],'KJ_Fabric'); m.up([q[0],q[2],q[3]],'KJ_Fabric')
    for i in range(n+1):
        u=217+i*w; m.cyl((u,-16.5,G),(u,-16.5,G+6.4),.17,'KJ_WhitePaint',10,r2=.11); m.cbox(u-.17,u+.17,-16.67,-16.33,G,G+6)
        if core.D<2:
            for s in(-1,1): m.cyl((u,-16.5,G+3.2),(u,-16.5+s*4.5,G+5.2),.07,'KJ_WhitePaint',7); m.cyl((u,-16.5,G+6.3),(u,-16.5+s*4.4,G+5.25),.02,'KJ_Steel',4,caps='') if core.D==0 else None
    m.box(216,278,-19.6,-13.4,G,G+.12,'KJ_BrickPave',skip='b'); m.cbox(216,278,-19.6,-13.4,G-.2,G+.12); return m
# ---------------------------------------------------------------- tapak
COAST=[(8,50),(20,58),(15.5,78),(19.6,86),(30.8,90),(54,90),(61,86),(66.5,77),(69,61),(164,61),(169,62.5),(330,62.5),(330,-190),(21,-190),(22,-170),(29,-120),(14,-117.5),(8,-114)]
PARK=[(139.5,108),(135.9,94),(141.7,84),(153.7,80),(170,79),(178,80),(197,79),(209,91),(217,104),(229,118),(225,135),(195,135),(170,124),(154,116)]
def inside(p,poly):
    x,y=p;c=False
    for i in range(len(poly)):
        (a,b),(d,e)=poly[i],poly[i-1]
        if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a: c=not c
    return c
def road(m,pts,w,z,mt='KJ_Asphalt',lane=False,kerb=False):
    P_=[V((*p,0)) for p in pts]; L=[];R=[]
    for i,p in enumerate(P_):
        a=(P_[i]-P_[i-1]).normalized() if i else (P_[1]-P_[0]).normalized(); b=(P_[i+1]-P_[i]).normalized() if i<len(P_)-1 else a; t=(a+b).normalized(); n=V((-t.y,t.x,0)); k=w/2/max(.5,n.dot(V((-a.y,a.x,0)))); L.append(p+n*k); R.append(p-n*k)
    up=V((0,0,z))
    for i in range(len(P_)-1): m.up([L[i]+up,R[i]+up,R[i+1]+up,L[i+1]+up],mt)
    if core.D==0 and lane:
        for a,b in zip(P_,P_[1:]):
            d=b-a; k=int(d.length/6); n=V((-d.y,d.x,0)).normalized()*.07
            for i in range(k): p=a+d*(i+.25)/k; q=a+d*(i+.7)/k; m.up([p+n+up*1.004,p-n+up*1.004,q-n+up*1.004,q+n+up*1.004],'KJ_LineWhite')
def terrain(u,v):
    e=max(0,min(1,(-78-v)/22))*max(0,min(1,(u-34)/40)); h=26*(1-math.exp(-max(0,(-80-v))/45))*e; return h*(1+.12*math.sin(u*.05)+.08*math.sin(v*.09+u*.03))
def site():
    g=M('SM_KJ_Tapak',(160,-20,0),'Tapak'); 
    g.prism(COAST,-4,G-.06,'KJ_Concrete','KJ_Grass'); g.prism(PARK,-4,G-.2,'KJ_Rock','KJ_Grass'); g.col.append([(*p,-4) for p in((8,62),(330,62),(330,-190),(24,-190))]+[(*p,G-.06) for p in((8,62),(330,62),(330,-190),(24,-190))])
    pave=lambda p,mt,z:g.up([(*q,z) for q in p],mt)
    pave([(9,50),(20,58),(60,60.4),(164,60.4),(200,60.4),(200,48),(186,40),(178,-8),(186,-58),(103,-62),(93,-59),(75,-79),(62,-79),(34,-79),(34,-116),(9,-114)],'KJ_BrickPave',G-.03)
    pave([(200,60.6),(326,60.6),(326,-58),(230,-58),(186,-62),(178,-8),(186,42)],'KJ_Asphalt',G-.02); pave([(60,-80),(100,-76),(104,-100),(84,-130),(62,-118)],'KJ_Asphalt',G-.02); pave([(28,-122),(66,-120),(70,-186),(23,-186)],'KJ_Asphalt',G-.03)
    pave([(21,59),(17,78),(21,85),(32,88.5),(53,88.5),(60,85),(65,76),(67,60.4)],'KJ_Concrete',G-.025)
    import os; wf=os.path.join(HERE,'osm_ways.json'); ways=json.load(open(wf))
    for k,w in(('45897092',7),('183801805',7),('223786473',10),('542347343',6),('339063150',7),('339253394',8),('339253395',8),('662100063',6),('662100069',6),('662100073',6),('662100077',6),('715746660',6),('715746661',6),('765583505',6)):
        p=[q for q in ways[k] if inside(q,COAST) and q[1]<60.5 and q[0]<326]
        if len(p)>1: road(g,p,w,G+.005+.003*(int(k)%5),lane=k in('223786473','183801805','339253394'))
    # bulatan
    c=ways['542347343']; cu=sum(p[0] for p in c)/len(c); cv=sum(p[1] for p in c)/len(c); g.cyl((cu,cv,G-.1),(cu,cv,G+.28),3.0,'KJ_LineWhite',20,mt='KJ_Grass')
    # kerb & tempat letak kereta: pulau hijau melengkung + garisan
    arcs=[[(222.5,47),(230,30),(235.5,12),(238,-8)],[(240,48),(247,30),(251.5,10),(253,-9)],[(257,48),(264,30),(270,10),(272,-9)],[(275,48),(283,28),(288,8),(289,-9)]]
    arcs+=[[(238,-24),(236,-36),(233,-41)],[(254,-24),(252,-36),(249,-41)],[(272,-24),(270,-36),(267,-41)]]; site.arcs=arcs
    for a in arcs:
        for p,q in zip(a,a[1:]):
            d=(V((*q,0))-V((*p,0))); n=V((-d.y,d.x,0)).normalized(); w=1.1; A=[V((*p,G))+n*w,V((*p,G))-n*w,V((*q,G))-n*w,V((*q,G))+n*w]; g.hexa(A,[x+V((0,0,.18)) for x in A],'KJ_LineWhite','KJ_Grass',skip='b')
            if core.D==0:
                for i in range(int(d.length/2.6)+1):
                    b=V((*p,G+.012))+d.normalized()*i*2.6
                    for s in(-1,1): e=d.normalized()*.05; x=b+n*s*1.2; y=b+n*s*6; g.up([x-e,x+e,y+e,y-e],'KJ_LineWhite')
    # lintasan pejalan kaki
    for i in range(6): g.up([(177.5+i*1.9,-18.5,G+.02),(178.5+i*1.9,-18.5,G+.02),(178.5+i*1.9,-12.5,G+.02),(177.5+i*1.9,-12.5,G+.02)],'KJ_LineWhite')
    # ---- tembok laut + batu
    s=M('SM_KJ_TembokLaut',(120,62,0),'Tapak'); R=random.Random(4); path=[(20,58),(15.5,78),(19.6,86),(30.8,90),(54,90),(61,86),(66.5,77),(69,61),(164,61),(169,62.5)]; path2=[(179,62.5),(330,62.5)]
    for P_ in(path,path2):
        for a,b in zip(P_,P_[1:]):
            a,b=V((*a,0)),V((*b,0)); d=b-a; n=V((-d.y,d.x,0)).normalized()
            if n.y<0 and abs(d.x)>abs(d.y): n=-n
            s.beam(a+V((0,0,G+.35)),b+V((0,0,G+.35)),.35,.75,'KJ_Concrete',caps=True); r=n.xy.to_3d(); 
            K=max(1,int(d.length/3)) if core.D<2 else 1
            for i in range(K): p=a+d*i/K; q=a+d*(i+1)/K; j=lambda:R.uniform(-.3,.3); s.up([p+V((0,0,G-.1)),q+V((0,0,G-.1)),q+n*5+V((0,0,-1.2)),p+n*5+V((0,0,-1.2))],'KJ_Rock')
            if core.D==0:
                for i in range(int(d.length*1.1)):
                    p=a+d*R.random()+n*R.uniform(.4,4.6); h=(p-a).dot(n); z=G-.1-(G+1.1)*h/5; r=R.uniform(.35,.85); c=p+V((0,0,z)); pts=[c+V((R.uniform(.6,1)*r*x,R.uniform(.6,1)*r*y,R.uniform(.4,.8)*r*w)) for x,y,w in((1,0,0),(0,1,0),(-1,0,0),(0,-1,0))]; t=c+V((0,0,.7*r))
                    for k in range(4): s.face([pts[k],pts[(k+1)%4],t],'KJ_Rock',c)
    # bukit selatan
    h=M('SM_KJ_Bukit',(190,-140,0),'Tapak'); st=(8,12,24)[core.D]; R=random.Random(9); us=list(range(34,331,st)); 
    if us[-1]<330: us.append(330)
    vs=list(range(-78,-191,-st)); vs+= [-190] if vs[-1]>-190 else []
    H=lambda u,v:G-.12+terrain(u,v)+(1.4*math.sin(u*1.3+v*.7) if terrain(u,v)>3 else 0)
    for a,b in zip(us,us[1:]):
        for c,d in zip(vs,vs[1:]): h.up([(a,c,H(a,c)),(b,c,H(b,c)),(b,d,H(b,d))],'KJ_Foliage'); h.up([(a,c,H(a,c)),(b,d,H(b,d)),(a,d,H(a,d))],'KJ_Foliage')
    # jambatan bata merah ke Taman Lagenda
    b=M('SM_KJ_JambatanTaman',(174,71,G),'Tapak'); n=(12,8,4)[core.D]; zt=lambda t:G+1.5*math.sin(math.pi*t); zb=lambda t:G-2.6+2.9*math.sin(math.pi*min(1,max(0,(t-.12)/.76)))**.7
    for i in range(n):
        t0,t1=i/n,(i+1)/n; v0,v1=61+20*t0,61+20*t1; b.up([(170.5,v0,zt(t0)),(177.5,v0,zt(t0)),(177.5,v1,zt(t1)),(170.5,v1,zt(t1))],'KJ_BrickPave'); b.up([(170.5,v0,zb(t0)),(177.5,v0,zb(t0)),(177.5,v1,zb(t1)),(170.5,v1,zb(t1))],'KJ_BrickRed',True)
        b.chex([(170.5,v0,zt(t0)-.4),(177.5,v0,zt(t0)-.4),(177.5,v1,zt(t1)-.4),(170.5,v1,zt(t1)-.4)],[(170.5,v0,zt(t0)),(177.5,v0,zt(t0)),(177.5,v1,zt(t1)),(170.5,v1,zt(t1))])
        for u,o in((170.5,-1),(177.5,1)):
            b.hexa([(u,v0,zb(t0)),(u,v1,zb(t1)),(u+.35*o,v1,zb(t1)),(u+.35*o,v0,zb(t0))],[(u,v0,zt(t0)+.95),(u,v1,zt(t1)+.95),(u+.35*o,v1,zt(t1)+.95),(u+.35*o,v0,zt(t0)+.95)],'KJ_BrickRed')
            if i%2==0 and core.D<2: b.box(u-.15,u+.5 if o>0 else u+.15,v0-.2,v0+.2,zt(t0),zt(t0)+1.4,'KJ_BrickRed')
    # papan iklan selamat datang
    p=M('SM_KJ_PapanAlu',(42,74,G),'Tapak'); p.cyl((42,74,G),(42,74,G+11),.55,'KJ_WhiteSteel',14); p.box(41.4,42.6,65,83,G+11,G+18,'KJ_Grey'); p.box(41.25,41.4,65.2,82.8,G+11.2,G+17.8,'KJ_WhitePaint')
    p.text('Selamat Datang ke','cabin',1.25,(41.24,74,G+15.7),(0,-1,0),(0,0,1),'KJ_SignBlue',.03); p.text('Langkawi','pacifico',3.4,(41.24,74,G+12.4),(0,-1,0),(0,0,1),'KJ_Orange',.03); p.cbox(41.4,42.6,73.4,74.6,G,G+11)
# ---------------------------------------------------------------- prop (mesh dikongsi)
def loft(m,secs,mts,r):
    for a,b in zip(secs,secs[1:]):
        for i in range(len(a)-1): m.face([a[i],a[i+1],b[i+1],b[i]],mts[i],r)
def ferry(name,h1,h2):
    """Feri laju generik (~34 x 8 m); bukan replika vesel berdaftar tertentu."""
    m=M(name,(0,0,0),'Prop'); S=[(-17,.96),(-10,1),(0,1),(7,.95),(12,.72),(15.5,.36),(17.6,.04)]; n=S if core.D<2 else S[::2]+[S[-1]]
    for s in(-1,1):
        secs=[]
        for x,k in n:
            b=3.9*k; sh=1.9+max(0,(x-4)/13.6)**2*1.3; secs.append([V((x-(1.6*(1-k) if x>10 else 0),0,-1.0 if x<14 else -.3)),V((x-(1.0*(1-k) if x>10 else 0),s*b*.72,-.6)),V((x-(.5*(1-k) if x>10 else 0),s*b*.95,.55)),V((x,s*b,sh*.62)),V((x,s*b,sh))])
        loft(m,secs,['KJ_HullRed',h1,h1,h2],(0,0,.6))
        for a,b in zip(secs,secs[1:]): m.up([a[-1],b[-1],V((b[-1].x,0,b[-1].z)),V((a[-1].x,0,a[-1].z))],'KJ_DeckBlack')
    a=n[0][1]*3.9; m.face([(-17,-a,1.9),(-17,a,1.9),(-17,a*.72,-.6),(-17,-a*.72,-.6)],h1,(0,0,.5))
    # superstruktur
    def sup(prof,z0,z1,hw,glass):
        for s in(-1,1):
            secs=[]
            for x,k,sl in prof: secs.append([V((x,s*hw*k,z0)),V((x-sl*.33,s*hw*k*.985,z0+(z1-z0)*.33)),V((x-sl*.78,s*hw*k*.95,z0+(z1-z0)*.78)),V((x-sl,s*hw*k*.88,z1)),V((x-sl,0,z1+.12))])
            loft(m,secs,['KJ_HullWhite','KJ_HullGlass' if glass else 'KJ_HullWhite','KJ_HullWhite','KJ_HullWhite'],(0,0,(z0+z1)/2))
            if core.D==0 and glass:
                for q in range(1,12):
                    x=prof[0][0]+(prof[-3][0]-prof[0][0])*q/12; m.box(x-.12,x+.12,*sorted((s*hw*.93,s*hw*.995)),z0+(z1-z0)*.33,z0+(z1-z0)*.78,'KJ_HullWhite')
        x=prof[0][0]; w=hw*prof[0][1]; m.face([(x,-w,z0),(x,w,z0),(x,w*.88,z1),(x,0,z1+.12),(x,-w*.88,z1)],'KJ_HullWhite',(0,0,z0))
    sup([(-13.5,1,0),(-6,1,0),(2,1,0),(7,.9,.8),(10,.66,1.6),(12.2,.3,2.4),(12.9,.02,2.7)],1.9,4.5,3.55,True); sup([(-8,1,0),(-2,1,0),(3,.95,.4),(5.6,.7,1.0),(7.0,.3,1.6),(7.3,.02,1.7)],4.5,6.6,2.9,True)
    m.box(-12.8,-8.4,-2.6,2.6,4.55,4.7,h2)
    if core.D<2:
        m.cyl((-1.5,0,6.7),(-1.9,0,10.2),.12,'KJ_HullWhite',8); m.beam((-1.7,-1.2,8.6),(-1.7,1.2,8.6),.1,.1,'KJ_HullWhite',caps=True); m.box(-2.1,-1.1,-.9,.9,7.4,7.6,'KJ_HullWhite')
        for y in(-2.1,2.1):
            for x in(-11.8,-10.2): m.cyl((x-.6,y,5.05),(x+.6,y,5.05),.36,'KJ_HullWhite',10,caps='tb')
    if core.D==0:
        for s in(-1,1): rail(m,[(-16.7,s*3.6,1.9),(-13.6,s*3.6,1.9)],1.0,'KJ_WhiteSteel',1.5,3,False); rail(m,[(8.5,s*3.2,2.1),(13,s*2.2,2.6),(16.8,s*.4,3.2)],.9,'KJ_WhiteSteel',1.5,2,False)
        for s in(-1,1):
            for x in range(-14,8,4): m.cyl((x,s*3.92,1.0),(x,s*4.12,1.0),.32,'KJ_Rubber',10,caps='tb')
    m.cbox(-17,12,-3.9,3.9,-1,4.5); m.cbox(-8,6,-2.9,2.9,4.5,6.7); return m
def props():
    R=random.Random(3)
    p=M('SM_KJ_Pokok_Palma',(0,0,0),'Prop'); t=[(0,0,0),(.15,.05,2.4),(.4,.1,4.8),(.8,.15,7)]
    for a,b in zip(t,t[1:]): p.cyl(a,b,.2-.03*a[2]/2.4,'KJ_Trunk',7,r2=.2-.03*b[2]/2.4,caps='')
    nf=(19,12,7)[core.D]; ns=(5,3,2)[core.D]; c=V(t[-1])
    for i in range(nf):
        a=2*math.pi*i/nf+R.uniform(-.15,.15); el=R.uniform(.15,.95); L=R.uniform(2.9,3.6); d=V((math.cos(a),math.sin(a),0)); sd=V((-d.y,d.x,0)); q=[]
        for j in range(ns+1): t_=j/ns; q.append((c+d*L*t_*math.cos(el*.6)+V((0,0,L*(math.sin(el)*t_-1.05*t_*t_))),.40*math.sin(math.pi*min(1,.12+t_*.88))+.02))
        for(a0,w0),(a1,w1) in zip(q,q[1:]):
            for s in(-1,1): p.face([a0,a1,a1+sd*s*w1-V((0,0,w1*.45)),a0+sd*s*w0-V((0,0,w0*.45))],'KJ_Palm',c-V((0,0,20)))
    p.cbox(-.2,.2,-.2,.2,0,7)
    for nm,sc,seed in(('A',1,1),('B',.8,5)):
        p=M('SM_KJ_Pokok_'+nm,(0,0,0),'Prop'); p.cyl((0,0,0),(0,0,3.2*sc),.22*sc,'KJ_Trunk',7,r2=.14*sc,caps=''); R=random.Random(seed)
        for x,y,z,r in((0,0,5,2.4),(1.3,.5,4.2,1.7),(-1.1,.9,4.4,1.8),(.1,-1.3,4.1,1.7)):
            bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=(2,1,1)[core.D],radius=r*sc); o=V((x,y,z))*sc
            for v in bm.verts: v.co*=R.uniform(.82,1.14)
            for f in bm.faces: p.face([v.co+o for v in f.verts],'KJ_Foliage',o)
            bm.free()
        p.cbox(-.25,.25,-.25,.25,0,3)
    p=M('SM_KJ_TiangLampu',(0,0,0),'Prop'); p.cyl((0,0,0),(0,0,.5),.22,'KJ_Grey',8); p.cyl((0,0,.5),(0,0,8),.09,'KJ_WhiteSteel',8,r2=.06); 
    for s in(-1,1): p.beam((0,0,7.9),(s*1.5,0,8.25),.07,.07,'KJ_WhiteSteel'); p.box(s*1.5-.45,s*1.5+.45,-.16,.16,8.2,8.32,'KJ_WhiteSteel'); p.box(s*1.5-.36,s*1.5+.36,-.12,.12,8.17,8.2,'KJ_Lamp')
    p.cbox(-.1,.1,-.1,.1,0,8)
    for nm in 'ABCD':
        p=M('SM_KJ_Kereta_'+nm,(0,0,0),'Prop'); b='KJ_Car'+nm; pr=[(-2.05,.35),(-2.1,.75),(-1.95,1.0),(-1.2,1.02),(1.0,.98),(1.9,.82),(2.1,.6),(2.08,.35)]
        for s in(-1,1): p.face([(x,s*.84,z) for x,z in pr],b,(0,0,.6))
        for a,c in zip(pr,pr[1:]+pr[:1]): p.face([(a[0],-.84,a[1]),(a[0],.84,a[1]),(c[0],.84,c[1]),(c[0],-.84,c[1])],b,(0,0,.65))
        lo=[(-1.85,-.8,1.0),(1.15,-.8,.97),(1.15,.8,.97),(-1.85,.8,1.0)]; hi=[(-1.35,-.62,1.46),(.35,-.62,1.48),(.35,.62,1.48),(-1.35,.62,1.46)]; p.hexa(lo,hi,'KJ_CarGlass',b,skip='b')
        for x in(-1.3,1.3):
            for s in(-1,1): p.cyl((x,s*.68,.31),(x,s*.86,.31),.31,'KJ_Rubber',12,caps='t',mt='KJ_Rubber'); p.cyl((x,s*.8,.31),(x,s*.87,.31),.17,'KJ_Steel',8) if core.D==0 else None
        if core.D<2:
            for s in(-.6,.6): p.box(2.02,2.12,s-.16,s+.16,.62,.74,'KJ_SignWhite'); p.box(-2.12,-2.04,s-.16,s+.16,.76,.9,'KJ_Red')
        p.cbox(-2.1,2.1,-.84,.84,.2,1.46)
    p=M('SM_KJ_Pasu',(0,0,0),'Prop'); p.box(-.45,.45,-.45,.45,0,.6,'KJ_BrickRed'); p.cyl((0,0,.6),(0,0,.95),.45,'KJ_BrickRed',14,r2=.85,mt='KJ_Trunk')
    for i in range(12): a=i*2.4; r=.75+.25*(i%3); p.face([(.12*math.cos(a+1.57),.12*math.sin(a+1.57),.95),(-.12*math.cos(a+1.57),-.12*math.sin(a+1.57),.95),(r*math.cos(a),r*math.sin(a),1.35+.25*(i%3))],'KJ_Palm',(0,0,-9))
    p.cbox(-.6,.6,-.6,.6,0,.95)
    ferry('SM_KJ_Feri_A','KJ_HullNavy','KJ_HullRed'); ferry('SM_KJ_Feri_B','KJ_HullWhite','KJ_Orange')
def placements():
    """(mesh, u, v, z, yaw darjah[, skala])"""
    R=random.Random(11); o=[]
    o+=[('SM_KJ_Feri_A',-140,-91.6,0,180),('SM_KJ_Feri_B',-50,-121.2,0,0),('SM_KJ_Feri_A',-73,17.9,0,0),('SM_KJ_Feri_B',-120,-12.4,0,180)]
    for a in site.arcs:
        for p,q in zip(a,a[1:]):
            d=V((*q,0))-V((*p,0)); t=d.normalized(); n=V((-t.y,t.x,0)); y=math.degrees(math.atan2(n.y,n.x))
            for i in range(int(d.length/2.6)):
                for s in(-1,1):
                    if R.random()<.58: c=V((*p,0))+t*(i+.5)*2.6+n*s*3.7; o.append(('SM_KJ_Kereta_'+R.choice('AAABCD'),c.x,c.y,G,y+(0 if R.random()<.5 else 180)))
            for i in range(int(d.length/8)): c=V((*p,0))+t*(i*8+3); o.append((R.choice(['SM_KJ_Pokok_Palma','SM_KJ_Pokok_B']),c.x,c.y,G+.1,R.uniform(0,360)))
            o.append(('SM_KJ_TiangLampu',p[0],p[1],G+.1,y))
    for u,v in((46,48),(49,48),(54,48),(58,48),(64,48),(67,48),(46,40),(49,40),(55,40),(68,40),(66,-88),(66,-94),(66,-100),(84,-86),(84,-91)): o.append(('SM_KJ_Kereta_'+R.choice('ABCD'),u,v,G,90 if v>0 else 0))
    for i in range(16): o.append(('SM_KJ_Pokok_Palma',74+i*5.8 if i<16 else 0,57.8,G,R.uniform(0,360)))
    for u,v in((84,22),(87,18),(82,28),(90,27),(120,-64),(128,-65),(136,-65),(144,-64),(152,-64),(112,-63),(160,-63)): o.append((R.choice(['SM_KJ_Pokok_A','SM_KJ_Pokok_B']),u,v,G,R.uniform(0,360)))
    for u,v in((104,52),(118,52),(132,52),(146,52),(160,45),(172,40),(184,8),(183,-28),(100,-74),(80,45)): o.append(('SM_KJ_Pasu',u,v,G,0))
    for u in range(80,200,20): o.append(('SM_KJ_TiangLampu',u,59.2,G,0))
    for u,v in((86,-84),(60,-124),(30,-150),(40,60),(25,80)): o.append(('SM_KJ_TiangLampu',u,v,G,90))
    k=0
    while k<340:
        u,v=R.uniform(40,328),R.uniform(-188,-84); h=terrain(u,v)
        if h>1.2: k+=1; o.append((R.choice(['SM_KJ_Pokok_A','SM_KJ_Pokok_B','SM_KJ_Pokok_A']),u,v,G+h-1.6,R.uniform(0,360),round(R.uniform(1.25,2.0),2)))
    k=0
    while k<26:
        u,v=R.uniform(136,228),R.uniform(80,134)
        if inside((u,v),PARK) and not(167<u<181 and v<90): k+=1; o.append((R.choice(['SM_KJ_Pokok_A','SM_KJ_Pokok_B','SM_KJ_Pokok_Palma']),u,v,G-.2,R.uniform(0,360)))
    return o
