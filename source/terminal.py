"""Bangunan Terminal Feri Penumpang Kuah."""
import core; from core import *
DK=2.5; HE=DK+9.6; P=6.06; VC=-55.45   # aras dek, eave, jarak tiang & tiang tengah (hasil penyelesaian kamera)
vk=lambda k:VC+k*P
# --- satah bumbung (dari garis valley/ridge satelit)
Wp=lambda u,v:HE+.45*(u+1.5)
R1=.45*15.5; R2=.45*21.5
En=lambda u,v:HE+R1*(32-u)/18
Em=lambda u,v:HE+R2*(45-u)/25
Cn=lambda u,v:HE+R2*(1-(v+55.5)/25)
Cs=lambda u,v:HE+R2*(1-(-55.5-v)/24.5)
Wn=lambda u,v:HE+R1*(28-v)/13.5
Ws=lambda u,v:HE+R1*(v-1)/13.5
AP=-11.0  # hujung prow
ROOF=[(Wp,[(-1.5,51),(-1.5,-30.5),(20,-55.5),(20,.5),(14,.5),(14,54)]),
 (En,[(14,54),(14,14.5),(32,28),(32,51)]),(En,[(14,14.5),(14,1),(32,1)]),
 (Wn,[(14,14.5),(77,14.5),(76,28),(32,28)]),(Ws,[(14,14.5),(32,1),(76,1),(77,14.5)]),
 (Em,[(20,.5),(20,-55.5),(45,-30.5),(45,.5)]),
 (Cn,[(-1.5,-30.5),(AP,-55.5),(20,-55.5)]),(Cn,[(20,-55.5),(65,-55.5),(62,-30.5),(45,-30.5)]),
 (Cs,[(AP,-55.5),(-1.5,-80),(14,-62.35),(32,-80),(62,-80),(65,-55.5)]),
 (Wp,[(-1.5,-80),(-1.5,-113),(14,-117.5),(14,-62.35)]),(En,[(14,-62.35),(14,-117.5),(32,-113),(32,-80)])]

def facade(m,p0,p1,z0,zt,nb,types='',cols=True,cap=True,upper=True):
    """Fasad 2 tingkat: kaca - jalur panel - kaca - jalur panel, tiang bulat bersalut."""
    f=Fr(p0,p1); w=f.L/nb; zt=zt if callable(zt) else (lambda s,z=zt:z); L0=core.D==0
    B=[(.0,.15,'p'),(.15,3.85,'g'),(3.85,5.3,'p'),(5.3,8.3,'g')] if upper else [(.0,.15,'p'),(.15,3.2,'g')]
    top=B[-1][1]
    for i in range(nb):
        t=types[i] if i<len(types) else 'g'
        if t=='s': continue
        a,b=i*w,(i+1)*w
        for lo,hi,k in B:
            lo+=z0;hi+=z0
            if k=='p' or t=='w': m.face([f(a,0,lo),f(b,0,lo),f(b,0,hi),f(a,0,hi)],'KJ_AluPanel',f((a+b)/2,-1,(lo+hi)/2)); continue
            if t=='l':
                m.face([f(a,.05,lo),f(b,.05,lo),f(b,.05,hi),f(a,.05,hi)],'KJ_Louvre',f((a+b)/2,-1,(lo+hi)/2))
                if L0:
                    for j in range(int((hi-lo)/.3)): z=lo+.15+j*.3; m.hexa([f(a+.3,.05,z),f(b-.3,.05,z),f(b-.3,.2,z-.08),f(a+.3,.2,z-.08)],[f(a+.3,.05,z+.05),f(b-.3,.05,z+.05),f(b-.3,.2,z-.03),f(a+.3,.2,z-.03)],'KJ_WhiteSteel',skip='02b')
                continue
            m.face([f(a,-.18,lo),f(b,-.18,lo),f(b,-.18,hi),f(a,-.18,hi)],'KJ_Glass',f((a+b)/2,-1,(lo+hi)/2))
            if core.D<2:
                m.face([f(a,-.18,lo),f(b,-.18,lo),f(b,0,lo),f(a,0,lo)],'KJ_AluPanel',f((a+b)/2,0,lo-1)); m.face([f(a,-.18,hi),f(b,-.18,hi),f(b,0,hi),f(a,0,hi)],'KJ_AluPanel',f((a+b)/2,0,hi+1))
            if L0:
                for j in range(1,4): s=a+w*j/4; f.box(m,s-.03,s+.03,-.18,-.10,lo,hi,'KJ_RailBronze',skip='bt0')
                z=lo+(hi-lo)*.68; f.box(m,a,b,-.18,-.11,z-.03,z+.03,'KJ_RailBronze',skip='013')
                if t=='d' and lo<z0+1:
                    for q in(-1,1): f.box(m,(a+b)/2+q*.12-.03,(a+b)/2+q*.12+.03,-.1,0,z0+.8,z0+1.8,'KJ_Steel')
        ss=[a,b]; 
        for br in getattr(facade,'breaks',[]):
            if a<br<b: ss.insert(1,br)
        pts=[f(a,0,z0+top),f(b,0,z0+top)]+[f(s,0,zt(s)) for s in ss[::-1]]
        m.face(pts,'KJ_AluPanel',f((a+b)/2,-5,z0+top))
    if cols:
        for i in range(nb+1):
            s=i*w; z=zt(min(max(s,.01),f.L-.01)); p=f(s,.28,z0)
            m.cyl(p,(p[0],p[1],z),.42,'KJ_AluPanel',12,caps='')
    q=[f(0,0,z0),f(f.L,0,z0),f(f.L,-.5,z0),f(0,-.5,z0)]; z=min(zt(.01),zt(f.L-.01)); m.chex(q,[(a,b,z) for a,b,_ in q])
    return f

def terminal():
    m=M('SM_KJ_Terminal',(0,-31,DK),'Terminal'); L0=core.D==0
    # ===== dek hadapan & struktur bawah
    dk=[(9,52),(-1.2,50),(-1.2,-49.5),(-2.9,-50.3),(-2.9,-60.6),(-1.2,-61.4),(-1.2,-113),(9,-116)]
    m.prism(dk,DK-.85,DK,'KJ_Concrete','KJ_FloorTile',bottom=True)
    for v0,v1 in((-116,-61.4),(-61.4,-49.5),(-49.5,52)): m.cbox(-1.2 if v0!=-61.4 else -2.9,9,v0,v1,DK-.85,DK)
    for k in range(-9,18):
        v=vk(k); x=-2.6 if k==0 else -.95
        m.box(x,8.5,v-.75,v+.75,DK-1.95,DK-.85,'KJ_Concrete',skip='t')
        if core.D<2:
            for u in(0,4,8): m.cyl((u,v,-4),(u,v,DK-1.9),.4,'KJ_Pile',10,caps='')
    # ===== fasad laut (menghadap barat), utara -> selatan
    def ztw(s):
        v=vk(17)-s
        return HE-.1+max(0,1-abs(v+55.5)/24.7)*3.1   # soffit prow condong turun ke dinding
    ty=''.join('l' if k in(16,7,-6) else 'g' for k in range(17,-9,-1)); ty=ty[:16]+'ss'+ty[18:]
    L=vk(17)-vk(-9); facade.breaks=[vk(17)+30.5+.0]
    fw=facade(m,(1.6,vk(17)),(1.6,vk(-9)),DK,ztw,26,ty); facade.breaks=[]
    m.box(1.6,2.2,vk(17),48,DK,HE,'KJ_AluPanel'); m.box(1.6,2.2,-112,vk(-9),DK,HE,'KJ_AluPanel')
    # panel segitiga di atas ruang porch
    zt=DK+9.2
    m.face([(1.6,vk(1),zt),(1.6,vk(-1),zt),(1.6,vk(-1),ztw(vk(17)-vk(-1))),(1.6,-55.5,HE+3.0),(1.6,vk(1),ztw(vk(17)-vk(1)))],'KJ_AluPanel',(5,-55,zt+2))
    # porch tengah: petak kaca menganjur
    q=[(1.6,vk(1)),(1.6,-52.2),(-.5,-52.2),(-1.3,-53),(-1.3,-58),(-.5,-58.8),(1.6,-58.8),(1.6,vk(-1))]
    for a,b in zip(q,q[1:]):
        n=2 if abs(a[1]-b[1])>4 else 1; facade(m,a,b,DK,zt,n,'dd' if n==2 else 'g',cols=False)
    for a in q[2:6]: m.cyl((*a,DK),(*a,zt),.36,'KJ_AluPanel',12,caps='')
    m.prism([(1.7,-51.9),(-.6,-51.9),(-1.65,-52.9),(-1.65,-58.1),(-.6,-59.1),(1.7,-59.1)],zt-.05,zt+.25,'KJ_AluPanel','KJ_RoofMetal',bottom=True)
    if L0:
        for v in(vk(1.55),vk(-1.55)): m.box(1.5,1.62,v-.9,v+.9,DK+9.3,DK+10.0,'KJ_Louvre')
    # ===== tetulang V & tiang condong di bawah prow
    for k in(5,7,11,13,15,17,-5,-7):
        for s in(-1,1): m.cyl((-.55,vk(k)+s*.25,DK),(-1.35,vk(k)+s*3.7,HE-.15),.14,'KJ_WhitePaint',10,r2=.11,caps='')
        m.box(-.95,-.15,vk(k)-.6,vk(k)+.6,DK,DK+.08,'KJ_Steel')
    for k,x in((2,-4.4),(1,-6.2),(0,-7.6),(-1,-6.2),(-2,-4.4)):
        v=vk(k); c=1-abs(v+55.5)/24.7; zp=HE+R2-.9; t=(x+11)/12.6; z=(zp+(HE+3-zp)*(t+(1-c)*0))*c+(HE-.6)*(1-c)+(1-c)*.6*(1-t); m.cyl((-.6 if k else -2.3,v,DK),(x,v,z),.13,'KJ_WhitePaint',10,caps='')
    # ===== bumbung
    for zf,p in ROOF: m.sheet([(u,v,zf(u,v)) for u,v in p],'KJ_RoofMetal','KJ_Soffit',.35)
    for zf,p in ROOF: m.chex([(u,v,zf(u,v)-.4) for u,v in p],[(u,v,zf(u,v)) for u,v in p])
    # dinding beza aras v=0.5
    m.face([(14,.5,HE+R1),(20,.5,HE+R2),(45,.5,HE),(32,.5,HE)],'KJ_AluPanel',(20,-9,HE+4)); 
    # soffit prow + fascia dalam
    nz=lambda p,d:(p[0],p[1],(Cn if p[1]>-55.5 else Cs)(*p)-d)
    A,B_,C_=(-1.5,-30.5),(AP,-55.5),(-1.5,-80)
    W0=(1.6,-55.5,HE+3.0)
    for e,sd in((A,-30.8),(C_,-80.2)): m.up([(*e,HE-.6),nz(B_,.9),W0],'KJ_Soffit',True); m.up([(*e,HE-.6),W0,(1.6,sd,HE-.1)],'KJ_Soffit',True)
    for p,q in((A,B_),(C_,B_)):
        P0,P1=nz(p,-.08),nz(q,-.08); N=10 if L0 else 1; r=(5,-55.5,HE)
        for i in range(N):
            a,b=[V(P0).lerp(V(P1),t) for t in(i/N,(i+1)/N)]; m.face([a,b,b-V((0,0,.98)),a-V((0,0,.98))],'KJ_AluPanel',r)
        m.beam(V(P0)+V((.25,0,-.03)),V(P1)+V((.25,0,-.03)),.5,.1,'KJ_AluPanel')
    # eave barat: soffit rata + bullnose bulat
    for v0,v1 in((51,-30.5),(-80,-113)):
        m.up([(-1.5,v0,HE-.2),(1.6,v0,HE-.2),(1.6,v1,HE-.2),(-1.5,v1,HE-.2)],'KJ_Soffit',True)
        N=max(1,int(abs(v0-v1)/3)) if L0 else 1
        m.cyl((-1.5,v0,HE-.02),(-1.5,v1,HE-.02),.42,'KJ_AluPanel',14,caps='tb')
        if L0:
            for i in range(1,N): v=v0+(v1-v0)*i/N; m.cyl((-1.5,v-.03,HE-.02),(-1.5,v+.03,HE-.02),.432,'KJ_WhiteSteel',14,caps='')
    # fascia gable utara/selatan/timur
    for a,b,zf,zg in(((-1.5,51),(14,54),Wp,Wp),((14,54),(32,51),En,En),((-1.5,-113),(14,-117.5),Wp,Wp),((14,-117.5),(32,-113),En,En),((76,1),(77,14.5),Ws,Ws),((77,14.5),(76,28),Wn,Wn),((62,-30.5),(65,-55.5),Cn,Cn),((65,-55.5),(62,-80),Cs,Cs)):
        m.beam((*a,zf(*a)-.25),(*b,zg(*b)-.25),.22,.7,'KJ_AluPanel',caps=True)
    for a,b in(((32,51),(32,28)),((32,28),(76,28)),((32,1),(76,1)),((45,.5),(45,-30.5)),((45,-30.5),(62,-30.5)),((32,-80),(62,-80)),((32,-80),(32,-113))): m.beam((*a,HE-.12),(*b,HE-.12),.45,.35,'KJ_WhiteSteel',caps=True)
    # ridge cap
    for a,b in(((14,.5,HE+R1),(14,54,HE+R1)),((14,14.5,HE+R1),(77,14.5,HE+R1)),((20,.5,HE+R2),(20,-55.5,HE+R2)),((AP,-55.5,HE+R2),(65,-55.5,HE+R2)),((14,-62.35,HE+R1),(14,-117.5,HE+R1))): m.beam(a,b,.55,.14,'KJ_WhiteSteel',caps=True)
    # ===== dinding lain (bukaan sebelah darat = tafsiran; tiada foto rujukan)
    gN=lambda s:min(Wp(31-s,0),En(31-s,0))-.36
    facade.breaks=[17]; facade(m,(31,48),(1.6,48),DK,gN,5,'gglgg'); facade.breaks=[29.4-17]
    facade(m,(1.6,-112),(31,-112),DK,lambda s:min(Wp(1.6+s,0),En(1.6+s,0))-.36,5,'gglgg'); facade.breaks=[]
    facade(m,(31,26.6),(31,48),DK,HE-.1,4,'gwgg'); facade(m,(75.5,26.6),(31,26.6),DK,HE-.1,7,'glggglg')
    facade.breaks=[12.5]; facade(m,(75.5,2),(75.5,26.6),DK,lambda s:min(Wn(0,2+s),Ws(0,2+s))-.36,4,'gwwg'); facade.breaks=[]
    facade(m,(31,-112),(31,-79),DK,HE-.1,5,'gwgwg'); facade(m,(31,-78.8),(62,-78.8),DK,HE-.1,5,'gglgg')
    m.box(44,45,-31,.5,DK+7,HE,'KJ_AluPanel'); m.box(45,62.5,-31.8,-31,DK+7,HE,'KJ_AluPanel')
    m.face([(62.5,-79,DK+7),(62.5,-31,DK+7),(62.5,-31,HE-.1),(62.5,-55.5,HE+R2-.4),(62.5,-79,HE-.1)],'KJ_AluPanel',(50,-55,DK+9))
    # ===== blok rendah timur + clerestory
    low=[(45,.5),(76,1.5),(88,2.3),(88.5,-13),(90.5,-32),(92.6,-52),(92,-59),(75,-78.6),(62,-78.6),(62,-31),(45,-31)]
    m.prism(low,DK+5.9,DK+7,'KJ_AluPanel','KJ_RoofMetal',bottom=True,mb='KJ_Soffit')
    m.col.append([(*p,DK) for p in low]+[(*p,DK+7) for p in low])
    for a,b,n,t in(((62,-78.6),(75,-78.6),2,'gg'),((75,-78.6),(92,-59),4,'gddg'),((92,-59),(92.6,-52),1,'g'),((92.6,-52),(90.5,-32),3,'glg'),((90.5,-32),(88.5,-13),3,'wlw'),((88.5,-13),(88,2.3),2,'ww'),((88,2.3),(76,1.5),2,'gw')): facade(m,a,b,DK,DK+5.95,n,t,upper=False)
    m.sheet([(71,-14,DK+8.4),(78,-14,DK+9.6),(78,-55,DK+9.6),(71,-55,DK+8.4)],'KJ_RoofMetal','KJ_Soffit',.25,'KJ_WhiteSteel'); m.sheet([(78,-14,DK+9.6),(85.5,-14,DK+8.4),(85.5,-55,DK+8.4),(78,-55,DK+9.6)],'KJ_RoofMetal','KJ_Soffit',.25,'KJ_WhiteSteel')
    for v in(-14.4,-54.6): m.face([(71.5,v,DK+7),(85,v,DK+7),(85,v,DK+8.3),(78,v,DK+9.4),(71.5,v,DK+8.3)],'KJ_AluPanel',(78,-34,DK+8))
    for u in(71.6,84.9): m.face([(u,-14.4,DK+7),(u,-54.6,DK+7),(u,-54.6,DK+8.3),(u,-14.4,DK+8.3)],'KJ_Glass',(78,-34,DK+7.5))
    m.prism([(70,-57),(82,-57),(82,-60),(71,-71.5),(70,-71.5)],DK+7,DK+7.35,'KJ_AluPanel','KJ_Grey')
    if core.D<2:   # plant bumbung
        for i in range(5): m.box(49+i*2.5,50.7+i*2.5,-24,-21,DK+7,DK+8.6,'KJ_WhiteSteel','KJ_Grey')
        m.cyl((54,-10,DK+7),(54,-10,DK+10),1.7,'KJ_Grey',16,mt='KJ_Black'); m.box(48,59,-6,-3,DK+7,DK+8.2,'KJ_Louvre','KJ_WhiteSteel')
    # sambungan ke Jetty Point + anjung drop-off
    m.box(88,102.5,-10,10,DK+5,DK+6,'KJ_Wall','KJ_RoofBeige',mb='KJ_Soffit'); m.box(90.5,102.5,-32,-10,DK+4.6,DK+5.4,'KJ_AluPanel','KJ_RoofMetal',mb='KJ_Soffit')
    for v in(9,3,-3,-11,-18,-25,-31):
        for u in(91.5,101.5): m.cyl((u,v,DK),(u,v,DK+4.8),.22,'KJ_WhitePaint',10,caps='')
    m.cyl((98.5,-67,DK),(98.5,-67,DK+4),.3,'KJ_WhitePaint',12,caps=''); m.cyl((98.5,-67,DK+4),(98.5,-67,DK+4.7),1.4,'KJ_WhitePaint',20,r2=3.4,caps=''); m.cyl((98.5,-67,DK+4.7),(98.5,-67,DK+5.1),3.4,'KJ_AluPanel',20,r2=.5,mt='KJ_RoofMetal')
    # annex piramid & loji servis selatan
    m.box(40.5,57.5,-99.5,-82.5,DK,DK+4.6,'KJ_Wall'); a=(49,-91,DK+7.6)
    c=[(39.5,-100.5),(58.5,-100.5),(58.5,-81.5),(39.5,-81.5)]; m.cbox(40.5,57.5,-99.5,-82.5,DK,DK+4.6)
    for i in range(4): m.up([(*c[i],DK+4.6),(*c[(i+1)%4],DK+4.6),a],'KJ_RoofMetal')
    m.up([(*p,DK+4.6) for p in c],'KJ_Soffit',True)
    for u0,u1,v0,v1,h in((37,46,-113,-104,3.6),(47,56,-116,-105,4.4),(33,38,-112,-103,3)): m.box(u0,u1,v0,v1,DK,DK+h,'KJ_Wall','KJ_Grey'); m.cbox(u0,u1,v0,v1,DK,DK+h)
    # platform/dolphin konkrit di hadapan fasad
    m.box(-6.6,-3.4,-78.3,-69,.55,2.15,'KJ_Concrete',bottom if False else None); m.cbox(-6.6,-3.4,-78.3,-69,-3,2.15)
    for v in(-76.6,-70.6): m.cyl((-5,v,-4),(-5,v,.6),.55,'KJ_Pile',10,caps='')
    # ===== huruf & susur tangan
    for t,a,b in(('TERMINAL FERI',-31.5,-48),('PENUMPANG KUAH',-65.2,-83.5)):
        L=abs(b-a); n=len(t)
        x=0; ws=[.42 if c in' I' else 1.18 if c=='M' else 1 for c in t]; sc=L/sum(ws)
        for c,w in zip(t,ws):
            if c!=' ': m.text(c,'cabin',1.45,(-1.30,a-(x+w/2)*sc,DK+.06),(0,-1,0),(0,0,1),'KJ_SignWhite',.1)
            x+=w
    e=-1.05; Z=DK
    rail(m,[(e,49.8,Z),(e,5.2,Z)],mt='KJ_RailBronze',n=5); rail(m,[(e,-4.6,Z),(e,-49.6,Z),(-2.75,-50.4,Z),(-2.75,-60.5,Z),(e,-61.3,Z),(e,-100.6,Z)],mt='KJ_RailBronze',n=5); rail(m,[(e,-110.6,Z),(e,-112.8,Z),(8.8,-115.8,Z)],mt='KJ_RailBronze',n=5)
    return m
