"""Tiga pier: Utara, Tengah, Selatan - dek, pavilion, gangway, ponton."""
import core; from core import *; from terminal import DK
def slab(m,u0,u1,v0,v1,z=DK,sp=6,floor='KJ_FloorTile',cap=1.0):
    m.box(u0,u1,v0,v1,z-.75,z,'KJ_Concrete',floor); m.cbox(u0,u1,v0,v1,z-.75,z)
    n=max(1,round((u1-u0)/sp)); w=v1-v0
    for i in range(n+1):
        u=u0+.9+(u1-u0-1.8)*i/n; m.box(u-.6,u+.6,v0+.35,v1-.35,z-.75-cap,z-.75,'KJ_Concrete',skip='t')
        if core.D<2:
            k=max(2,round(w/5)+1)
            for j in range(k): v=v0+1.1+(w-2.2)*j/(k-1); m.cyl((u,v,-4),(u,v,z-.75-cap),.36,'KJ_Pile',10,caps='')
def gable(m,u0,u1,v0,v1,ze,rise,ax='u',t=.22,louvre=True,under='KJ_Soffit'):
    """Bumbung dua cerun; ax = arah rabung."""
    if ax=='u': vm=(v0+v1)/2; A=[(u0,v0,ze),(u1,v0,ze),(u1,vm,ze+rise),(u0,vm,ze+rise)]; B=[(u0,v1,ze),(u1,v1,ze),(u1,vm,ze+rise),(u0,vm,ze+rise)]; ends=[[(u,v0,ze-.1),(u,v1,ze-.1),(u,vm,ze+rise-.1)] for u in(u0+.6,u1-.6)]; rd=((u0,vm,ze+rise),(u1,vm,ze+rise)); ea=[((u0,v,ze-.12),(u1,v,ze-.12)) for v in(v0,v1)]
    else: um=(u0+u1)/2; A=[(u0,v0,ze),(u0,v1,ze),(um,v1,ze+rise),(um,v0,ze+rise)]; B=[(u1,v0,ze),(u1,v1,ze),(um,v1,ze+rise),(um,v0,ze+rise)]; ends=[[(u0,v,ze-.1),(u1,v,ze-.1),(um,v,ze+rise-.1)] for v in(v0+.6,v1-.6)]; rd=((um,v0,ze+rise),(um,v1,ze+rise)); ea=[((u,v0,ze-.12),(u,v1,ze-.12)) for u in(u0,u1)]
    c=((u0+u1)/2,(v0+v1)/2,ze)
    for s in(A,B): m.sheet(s,'KJ_RoofMetal',under,t,'KJ_WhiteSteel')
    m.chex([(u0,v0,ze-.2),(u1,v0,ze-.2),(u1,v1,ze-.2),(u0,v1,ze-.2)],[(u0,v0,ze+.05),(u1,v0,ze+.05),(u1,v1,ze+.05),(u0,v1,ze+.05)]) 
    m.beam(*rd,.4,.12,'KJ_WhiteSteel',caps=True)
    if core.D<2:
        for a,b in ea: m.beam(a,b,.26,.26,'KJ_WhiteSteel',caps=True)
    if louvre:
        for e in ends: m.face(e,'KJ_Louvre',c); m.face(e,'KJ_Louvre',[2*sum(p[i] for p in e)/3-c[i] for i in range(3)])
def posts(m,us,vs,z0,z1,r=.2,mt='KJ_WhitePaint'):
    for u in us:
        for v in vs: m.cyl((u,v,z0),(u,v,z1),r,mt,12,caps=''); m.cbox(u-r,u+r,v-r,v+r,z0,z1)
def rng(a,b,s): n=max(1,round(abs(b-a)/s)); return[a+(b-a)*i/n for i in range(n+1)]
def bench(m,u,v,ax='u',L=2.4):
    if core.D: return
    a=(u-L/2,u+L/2,v-.22,v+.22) if ax=='u' else(u-.22,u+.22,v-L/2,v+L/2); m.box(*a,DK+.42,DK+.47,'KJ_Steel')
    for s in(-.8,.8): q=(u+s,v) if ax=='u' else(u,v+s); m.box(q[0]-.04,q[0]+.04,q[1]-.04,q[1]+.04,DK,DK+.42,'KJ_Grey')
def sign(m,p,txt,ax='u'):
    """Papan gantung kecil (dua muka)."""
    u,v,z=p; w=max(.9,.36*len(txt)); a=(u-.05,u+.05,v-w/2,v+w/2) if ax=='u' else(u-w/2,u+w/2,v-.05,v+.05); m.box(*a,z,z+.6,'KJ_BoardBlue',skip='')
    if core.D: return
    for s in(-1,1): m.text(txt,'cabin',.42,(u+s*.052,v,z+.16) if ax=='u' else(u,v+s*.052,z+.16),(0,s,0) if ax=='u' else(-s,0,0),(0,0,1),'KJ_SignWhite',.006)
def bridge(m,a,b,w,steel='KJ_BlueSteel',h=2.9,glass=False,bay=3.0,floor='KJ_DeckBlack',roof='flat',supp=0):
    """Laluan berkekuda bertutup a->b (boleh landai). a,b=(u,v,z lantai)."""
    a,b=V(a),V(b); L=(b-a).length; d=V((b.x-a.x,b.y-a.y,0)).normalized(); n=V((d.y,-d.x,0)); up=V((0,0,1)); Pt=lambda s,o,z:a+(b-a)*(s/L)+n*o+up*z; N=max(1,round(L/bay)); H=w/2; L0=core.D==0
    q=[Pt(0,-H,0),Pt(L,-H,0),Pt(L,H,0),Pt(0,H,0)]; m.hexa([p-up*.35 for p in q],q,steel if not glass else 'KJ_Concrete',floor); m.chex([p-up*.35 for p in q],q)
    for s in(-1,1):
        o=s*H; m.chex([Pt(0,o-.06,0),Pt(L,o-.06,0),Pt(L,o+.06,0),Pt(0,o+.06,0)],[Pt(0,o-.06,1.1),Pt(L,o-.06,1.1),Pt(L,o+.06,1.1),Pt(0,o+.06,1.1)])
        for z in(.08,h): m.beam(Pt(0,o,z),Pt(L,o,z),.16,.18,steel)
        if core.D<2:
            for i in range(N+1): m.beam(Pt(L*i/N,o,0),Pt(L*i/N,o,h),.13,.13,steel)
            for i in range(N):
                s0,s1=L*i/N,L*(i+1)/N; m.beam(Pt(s0,o,.1 if i%2 else h-.1),Pt(s1,o,h-.1 if i%2 else .1),.09,.09,steel)
        if L0 and not glass:
            for z in(.35,.62,.89,1.12): m.beam(Pt(0,o-s*.09,z),Pt(L,o-s*.09,z),.045,.045,steel)
        if glass:
            r=Pt(L/2,0,h/2)
            for g in(0,.02): m.face([Pt(0,o-s*(.08+g),.2),Pt(L,o-s*(.08+g),.2),Pt(L,o-s*(.08+g),1.9),Pt(0,o-s*(.08+g),1.9)],'KJ_GlassTeal',r if g==0 else Pt(L/2,o*3,h/2))
    if roof=='barrel':
        pr=[(-H-.55,h+.1),(-H*.5,h+.5),(0,h+.62),(H*.5,h+.5),(H+.55,h+.1)]
        for(o0,z0),(o1,z1) in zip(pr,pr[1:]): m.sheet([Pt(0,o0,z0),Pt(L,o0,z0),Pt(L,o1,z1),Pt(0,o1,z1)],'KJ_RoofMetal','KJ_RoofUnder',.08)
        for o in(-H-.55,H+.55): m.cyl(Pt(0,o,h+.08),Pt(L,o,h+.08),.13,'KJ_WhiteSteel',8,caps='tb')
    else: m.sheet([Pt(-.2,-H-.35,h+.12),Pt(L+.2,-H-.35,h+.12),Pt(L+.2,0,h+.4),Pt(-.2,0,h+.4)],'KJ_RoofMetal','KJ_RoofUnder',.07,'KJ_WhiteSteel'); m.sheet([Pt(-.2,H+.35,h+.12),Pt(L+.2,H+.35,h+.12),Pt(L+.2,0,h+.4),Pt(-.2,0,h+.4)],'KJ_RoofMetal','KJ_RoofUnder',.07,'KJ_WhiteSteel')
    if L0:
        for i in range(N+1): m.beam(Pt(L*i/N,-H,h),Pt(L*i/N,H,h),.1,.12,steel)
    if supp:
        k=max(1,round(L/supp))
        for i in range(k):
            s=L*(i+.5)/k; z=Pt(s,0,0).z-.35; c=[Pt(s-.55,-H-.2,0),Pt(s+.55,-H-.2,0),Pt(s+.55,H+.2,0),Pt(s-.55,H+.2,0)]; m.hexa([(p.x,p.y,z-1) for p in c],[(p.x,p.y,z) for p in c],'KJ_Concrete')
            if core.D<2:
                for o in(-H*.7,H*.7): p=Pt(s,o,0); m.cyl((p.x,p.y,-4),(p.x,p.y,z-1),.38,'KJ_Pile',10,caps='')
def pile(m,u,v,top=3.6):
    m.cyl((u,v,-4),(u,v,top),.45,'KJ_Pile',14,caps='',); m.cyl((u,v,top),(u,v,top+.12),.5,'KJ_WhitePaint',14); m.cyl((u,v,top+.12),(u,v,top+.75),.5,'KJ_WhitePaint',14,r2=.08); m.cbox(u-.45,u+.45,v-.45,v+.45,-4,top+.7)
PT=.95
def pontoon(m,u0,u1,v0,v1,canopy=None,piles='',rails=''):
    m.box(u0,u1,v0,v1,-.75,PT,'KJ_Rubber','KJ_DeckRed'); m.cbox(u0,u1,v0,v1,-.75,PT)
    if core.D<2:
        for v,s in((v0,-1),(v1,1)):
            for u in rng(u0+.8,u1-.8,3): m.box(u-.25,u+.25,*sorted((v,v+s*.28)),-.3,PT-.05,'KJ_Rubber')
            m.box(u0,u1,*sorted((v-s*.12,v)),PT,PT+.09,'KJ_Yellow',skip='b')
    if core.D==0:
        for u in rng(u0+1.5,u1-1.5,6):
            for v in(v0+.35,v1-.35): m.cyl((u,v,PT),(u,v,PT+.32),.11,'KJ_Black',8); m.beam((u-.24,v,PT+.27),(u+.24,v,PT+.27),.09,.09,'KJ_Black',caps=True)
    if canopy:
        a,b,c,d=canopy; h=PT+2.9
        for u in rng(a+.5,b-.5,4.2):
            for v in(c+.45,d-.45): m.beam((u,v,PT),(u,v,h),.15,.15,'KJ_BlueSteel'); m.cbox(u-.08,u+.08,v-.08,v+.08,PT,h)
            if core.D==0: m.beam((u,c+.45,h-.5),(u,(c+d)/2,h+.2),.08,.08,'KJ_BlueSteel'); m.beam((u,d-.45,h-.5),(u,(c+d)/2,h+.2),.08,.08,'KJ_BlueSteel')
        gable(m,a,b,c,d,h,max(.35,(d-c)*.07),'u',.12,False,'KJ_RoofUnder')
    for q in piles.split():
        u,v=map(float,q.split(',')); pile(m,u,v); m.box(min(max(u,u0),u1)-.7,min(max(u,u0),u1)+.7,min(max(v,v0),v1)-.7,min(max(v,v0),v1)+.7,PT-.35,PT-.05,'KJ_Black') if core.D==0 else None
    for r in rails.split('|'):
        if r: a,b,c,d=map(float,r.split(',')); rail(m,[(a,b,PT),(c,d,PT)],mt='KJ_RailBronze',post=1.2,n=5)
def pav(m,u0,u1,vs,ze=DK+3.7,up=1.5):
    """Pavilion bertingkat: 3 bumbung gable, tengah lebih tinggi (rabung ikut v)."""
    v0,va,vb,v1=vs; ov=.9
    gable(m,u0-ov,u1+ov,v0-ov,va+.3,ze,1.5,'v'); gable(m,u0-ov,u1+ov,vb-.3,v1+ov,ze,1.5,'v'); gable(m,u0-ov-.5,u1+ov+.5,va-.7,vb+.7,ze+up,1.9,'v')
    posts(m,(u0+.7,u1-.7),(v0+.7,v1-.7),DK,ze); posts(m,(u0+.7,u1-.7),(va,vb),DK,ze+up)
    for u in(u0+.7,u1-.7): m.beam((u,va,ze-.1),(u,vb,ze-.1),.22,.35,'KJ_WhitePaint')
    if core.D==0:
        for v in(v0+2,v1-2): m.box((u0+u1)/2-.6,(u0+u1)/2+.6,v-.1,v+.1,ze-.05,ze+.03,'KJ_Lamp')

def north():
    m=M('SM_KJ_Pier_Utara',(-50,77.5,DK),'Pier'); bridge(m,(3.3,51.5,DK),(-11.8,78,DK),4.6,'KJ_WhiteSteel',3.0,True,3,'KJ_FloorTile','barrel',10)
    slab(m,-24,-15.5,67.5,87.5); slab(m,-82,-24,73,82); slab(m,-90.5,-82,67.5,87.5)
    m.box(-15.5,-11,75.5,81,DK-.75,DK,'KJ_Concrete','KJ_FloorTile'); m.cbox(-15.5,-11,75.5,81,DK-.75,DK)
    pav(m,-24,-15.5,(67.5,73.5,81.5,87.5)); pav(m,-90.5,-82,(67.5,73.5,81.5,87.5))
    gable(m,-81.6,-24.4,72.3,82.7,DK+3.7,1.4,'u'); posts(m,rng(-78,-28,6.2),(73.6,81.4),DK,DK+3.7)
    for u in rng(-72,-34,9): bench(m,u,77.5); 
    for u in(-70,-54,-38): sign(m,(u,77.5,DK+2.7),'1' if u==-70 else 'JETI A','u')
    Z=DK; rail(m,[(-81.8,73.2,Z),(-24.2,73.2,Z)]); rail(m,[(-81.8,81.8,Z),(-24.2,81.8,Z)])
    rail(m,[(-82.2,67.7,Z),(-90.3,67.7,Z),(-90.3,87.3,Z),(-82.2,87.3,Z)]); rail(m,[(-23.8,67.7,Z),(-15.7,67.7,Z),(-15.7,75.4,Z)]); rail(m,[(-15.7,81.2,Z),(-15.7,87.3,Z),(-23.8,87.3,Z)]); rail(m,[(-15.5,81,Z),(-11.2,81,Z)])
    for v0,v1,vg in((83.1,88.2,84.6),(66.8,71.9,70.4)):
        o=v1-.4 if v0>75 else v0+.4
        pontoon(m,-66,-41,v0,v1,(-58.5,-48.5,vg-1.3,vg+1.3),f'-66.5,{o} -40.5,{o}')
        bridge(m,(-24,vg,DK),(-42,vg,PT+.1),2.1); bridge(m,(-82,vg,DK),(-65,vg,PT+.1),2.1)
    return m
def endpont(m,u0,u1,v0,v1,can):
    vm=(v0+v1)/2; pontoon(m,u0,u1,v0,v1,can,f'{u0-.6},{v0+1} {u0-.6},{v1-1} {u1-3},{v0-.6} {u1-3},{v1+.6} {u0+8},{v1+.6} {u0+8},{v0-.6}',f'{u0+.3},{v0+.3},{u0+.3},{v1-.3}')
def middle():
    m=M('SM_KJ_Pier_Tengah',(-70,0,DK),'Pier'); bridge(m,(-1,.3,DK),(-30,.3,DK),8.0,'KJ_WhiteSteel',3.2,True,3.2,'KJ_FloorTile','barrel',9.5)
    slab(m,-46.5,-30,-8.8,10); slab(m,-79,-46.5,-4.2,6.8)
    pav(m,-46.5,-30,(-8.8,-4,5.5,10),up=1.6)
    gable(m,-78.8,-46.8,-4.9,7.5,DK+3.8,1.5,'u'); posts(m,rng(-76,-50,6.5),(-3.6,6.2),DK,DK+3.8)
    for u in(-73,-66,-59,-52): bench(m,u,1.2)
    sign(m,(-48,1.2,DK+2.7),'JETI B'); sign(m,(-31.5,.3,DK+2.6),'KETIBAAN'); sign(m,(-77,1.2,DK+2.7),'3')
    # kanopi kaca teal selatan
    m.sheet([(-78,-4.9,DK+3.7),(-57,-4.9,DK+3.7),(-57,-7,DK+3.3),(-78,-7,DK+3.3)],'KJ_GlassTeal','KJ_GlassTeal',.06,'KJ_WhiteSteel'); slab(m,-57.5,-54.5,-7.4,-4.2,sp=9)
    Z=DK; rail(m,[(-54.4,-4,Z),(-46.7,-4,Z)]); rail(m,[(-78.8,-1,Z),(-78.8,-4,Z),(-57.5,-4,Z)]); rail(m,[(-57.3,-4.2,Z),(-57.3,-7.2,Z),(-54.7,-7.2,Z),(-54.7,-4.2,Z)]); rail(m,[(-78.8,3,Z),(-78.8,6.6,Z),(-60,6.6,Z)]); rail(m,[(-57.6,6.6,Z),(-46.6,6.6,Z)])
    rail(m,[(-46.3,-4.4,Z),(-46.3,-8.6,Z),(-30.2,-8.6,Z),(-30.2,-3.9,Z)]); rail(m,[(-46.3,7,Z),(-46.3,9.8,Z),(-44,9.8,Z)]); rail(m,[(-41.6,9.8,Z),(-30.2,9.8,Z),(-30.2,4.6,Z)])
    bridge(m,(-58.8,8.1,DK),(-74,8.1,PT+.1),2.1); m.box(-59.9,-57.7,6.8,9.2,DK-.4,DK,'KJ_Concrete','KJ_DeckBlack'); m.cbox(-59.9,-57.7,6.8,9.2,DK-.4,DK)
    pontoon(m,-85,-62,9.4,13,None,'-85.6,11 -61.4,11'); pontoon(m,-84.8,-74,6.95,9.4)
    m.box(-44,-41.6,10,11.4,DK-.4,DK,'KJ_Concrete','KJ_DeckBlack'); m.cbox(-44,-41.6,10,11.4,DK-.4,DK); bridge(m,(-41.6,10.9,DK),(-29,10.9,PT+.1),1.9); pontoon(m,-46.5,-26,11.95,14.6,None,'-47.1,13.3 -25.4,13.3'); pontoon(m,-29,-26,9.9,11.95)
    bridge(m,(-79,1,DK),(-99.5,-.8,PT+.12),3.4); endpont(m,-141,-98.5,-7,6.9,(-138,-101.5,-5.6,4.8))
    return m
def south():
    m=M('SM_KJ_Pier_Selatan',(-78,-105,DK),'Pier'); c=-105.4
    bridge(m,(-1,c,DK),(-30,c,DK),8.6,'KJ_WhiteSteel',3.2,True,3.2,'KJ_FloorTile','barrel',9.5)
    slab(m,-47,-30,-111,-99.4); slab(m,-67,-47,-110,-100.6); slab(m,-84,-67,-114.4,-96.2); slab(m,-96,-84,-109.8,-100.6)
    gable(m,-46.6,-29.4,-111.8,-98.8,DK+4.4,1.7,'u'); posts(m,rng(-45,-31.5,6.5),(-110.2,-100.2),DK,DK+4.4)
    gable(m,-66.8,-46.4,-110.6,-100,DK+3.7,1.4,'u'); posts(m,rng(-64,-50,7),(-109.4,-101.2),DK,DK+3.7)
    pav(m,-84,-67,(-114.4,-109.4,-101,-96.2),up=1.6); gable(m,-96.6,-85.2,-110.4,-100,DK+3.7,1.4,'u'); posts(m,(-94.8,-88),(-109.2,-101.2),DK,DK+3.7)
    for u in(-90,-60,-53,-40): bench(m,u,c)
    sign(m,(-48,c,DK+2.7),'JETI C'); sign(m,(-31.5,c,DK+2.6),'PERLEPASAN'); sign(m,(-85.5,c,DK+2.7),'5')
    Z=DK
    for s in(-1,1):
        y=lambda d:c+s*d
        rail(m,[(-30.2,y(4.6),Z),(-30.2,y(5.5),Z),(-46.8,y(5.5),Z),(-46.8,y(4.5),Z),(-66.8,y(4.5),Z)]); rail(m,[(-67.2,y(8.7),Z),(-83.8,y(8.7),Z),(-83.8,y(4.4),Z),(-95.8,y(4.3),Z),(-95.8,y(2.2),Z)])
        g=y(7.6)
        if core.D<3:
            lo,hi=sorted((y(4.4),y(9.6))); m.box(-19.6,-16.6,lo,hi,DK-.5,DK,'KJ_Concrete','KJ_DeckBlack'); m.cbox(-19.6,-16.6,lo,hi,DK-.5,DK); rail(m,[(-16.7,y(4.7),Z),(-16.7,y(9.4),Z),(-19.5,y(9.4),Z)]); m.cyl((-18.1,y(8.4),-4),(-18.1,y(8.4),DK-.5),.36,'KJ_Pile',10,caps='')
        bridge(m,(-19.4,g,DK),(-38,g,PT+.1),2.1); lo,hi=sorted((y(6.5),y(10.9))); pontoon(m,-64.5,-37,lo,hi,(-64,-47.5,min(y(6.6),y(8.8)),max(y(6.6),y(8.8))),f'-50,{y(11.4)} -36.3,{y(10.2)}')
    bridge(m,(-96,-104.6,DK),(-119.5,-104.6,PT+.12),3.6); endpont(m,-157,-118.5,-111.2,-96.8,(-154.5,-120.5,-109.6,-98.6))
    return m
