"""Perkakas mesh asas. Semua ukuran dalam meter, Z ke atas, Z=0 paras laut purata."""
import bpy, bmesh, math, os
from mathutils import Vector as V, Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); TEX=os.path.join(HERE,'..','textures')
D=0                      # aras LOD semasa (0,1,2) - ditukar oleh build.py
MATS={}                  # nama -> (warna, rough, metal, texture, saiz tile (u,v) m, extra)
def mat(n,c=(1,1,1),r=.6,m=0,tex=None,tile=(2,2),**k): MATS[n]=dict(c=c,r=r,m=m,tex=tex,tile=tile,**k)
W=(1,1,1)
mat('KJ_RoofMetal',tex='RoofMetal',tile=(2,2)); mat('KJ_RoofBeige',tex='RoofBeige',tile=(3.2,3.2)); mat('KJ_RoofUnder',tex='RoofUnder')
mat('KJ_AluPanel',tex='AluPanel',tile=(3,2.4)); mat('KJ_Soffit',tex='Soffit'); mat('KJ_Louvre',tex='Louvre',tile=(1.6,1.6))
mat('KJ_Concrete',tex='Concrete',tile=(3,3)); mat('KJ_Pile',tex='Pile',tile=(4,8),zuv=True); mat('KJ_Rock',tex='Rock',tile=(9,9))
mat('KJ_Glass',tex='GlassDark',tile=(6,3.2),glow=(.9,.78,.5,0)); mat('KJ_GlassTeal',(.35,.62,.58),.15,.1)
mat('KJ_BrickPave',tex='BrickPave',tile=(2,2)); mat('KJ_Asphalt',tex='Asphalt',tile=(4,4)); mat('KJ_FloorTile',tex='FloorTile',tile=(2.4,2.4))
mat('KJ_DeckRed',tex='DeckRed',tile=(2,2)); mat('KJ_DeckBlack',tex='DeckBlack',tile=(1.6,1.6)); mat('KJ_Grass',tex='Grass',tile=(6,6))
mat('KJ_Fabric',tex='Fabric',tile=(3,3),two=True); mat('KJ_Foliage',tex='Foliage',tile=(4.5,4.5),two=True)
mat('KJ_WhitePaint',(.86,.87,.88),.45); mat('KJ_WhiteSteel',(.88,.89,.90),.35,.1); mat('KJ_BlueSteel',(.105,.15,.215),.45,.3)
mat('KJ_Steel',(.62,.63,.64),.3,.9); mat('KJ_RailBronze',(.20,.185,.17),.45,.6); mat('KJ_Rubber',(.03,.03,.032),.85)
mat('KJ_Wall',(.80,.79,.76),.8); mat('KJ_Grey',(.36,.37,.39),.7); mat('KJ_Black',(.03,.03,.035),.6)
mat('KJ_Orange',(.80,.33,.05),.65); mat('KJ_Yellow',(.88,.60,.05),.65); mat('KJ_Red',(.60,.05,.05),.6); mat('KJ_Lime',(.42,.58,.08),.65)
mat('KJ_LineWhite',(.80,.80,.78),.8); mat('KJ_SignWhite',(.95,.95,.95),.4,glow=(1,1,1,0)); mat('KJ_SignBlue',(.03,.16,.55),.4,glow=(.25,.5,1,0))
mat('KJ_Lamp',(.95,.93,.85),.4,glow=(1,.86,.6,0)); mat('KJ_BoardGreen',(.06,.23,.16),.5); mat('KJ_BoardBlue',(.04,.14,.32),.5)
mat('KJ_Trunk',(.30,.25,.20),.95); mat('KJ_Palm',(.085,.17,.04),.8,two=True); mat('KJ_BrickRed',(.55,.22,.17),.85)
mat('KJ_HullWhite',(.88,.88,.88),.25); mat('KJ_HullNavy',(.03,.06,.20),.25); mat('KJ_HullRed',(.62,.05,.04),.25); mat('KJ_HullGlass',(.02,.025,.03),.08,.2)
mat('KJ_CarGlass',(.03,.036,.042),.1,.2); mat('KJ_CarA',(.75,.76,.78),.25,.4); mat('KJ_CarB',(.42,.03,.03),.25,.3); mat('KJ_CarC',(.05,.06,.08),.2,.4); mat('KJ_CarD',(.10,.20,.40),.25,.4); mat('KJ_Buoy',(.85,.22,.04),.6)

_bm={}
def bmat(n):
    if n in _bm: return _bm[n]
    p=MATS[n]; m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*p['c'],1); b.inputs['Roughness'].default_value=p['r']; b.inputs['Metallic'].default_value=p['m']
    m.use_backface_culling=not p.get('two',False)
    if p['tex']:
        def img(s,cs):
            f=os.path.join(TEX,f"{p['tex']}_{s}.jpg")
            if not os.path.exists(f): return None
            i=bpy.data.images.load(f,check_existing=True); i.colorspace_settings.name=cs; n=t.nodes.new('ShaderNodeTexImage'); n.image=i; return n
        a=img('BaseColor','sRGB'); t.links.new(a.outputs['Color'],b.inputs['Base Color'])
        o=img('ORM','Non-Color')
        if o:
            s=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(o.outputs['Color'],s.inputs[0]); t.links.new(s.outputs[1],b.inputs['Roughness']); t.links.new(s.outputs[2],b.inputs['Metallic'])
        q=img('Normal','Non-Color')
        if q:
            nm=t.nodes.new('ShaderNodeNormalMap'); t.links.new(q.outputs['Color'],nm.inputs['Color']); t.links.new(nm.outputs['Normal'],b.inputs['Normal'])
    _bm[n]=m; return m

class M:
    """Pengumpul mesh untuk satu komponen (jadi satu static mesh SM_...)."""
    all=[]
    def __init__(s,name,pivot=(0,0,0),group='Struktur'): s.name,s.pivot,s.group=name,V(pivot),group; s.f=[]; s.col=[]; M.all.append(s)
    def face(s,pts,m,ref=None,uv=None):
        p=[V(q) for q in pts]
        n=V((0,0,0))
        for i in range(len(p)): n+=(p[i]-p[0]).cross(p[(i+1)%len(p)]-p[0])
        if n.length<1e-9: return
        n.normalize()
        if ref is not None:
            c=sum(p,V((0,0,0)))/len(p); r=V(ref)
            if (c-r).dot(n)<0: p.reverse(); n=-n; uv=uv and uv[::-1]
        if uv is None:
            tu,tv=MATS[m]['tile']
            if abs(n.z)>.999: a,b=V((1,0,0)),V((0,1,0))
            else: a=V((0,0,1)).cross(n).normalized(); b=n.cross(a)
            z=MATS[m].get('zuv')
            uv=[(q.dot(a)/tu,(q.z+4)/tv if z else q.dot(b)/tv) for q in p]
        s.f.append((p,m,uv))
    def up(s,pts,m,down=False):
        c=sum((V(q) for q in pts),V((0,0,0)))/len(pts); s.face(pts,m,c+V((0,0,50 if down else -50)))
    def hexa(s,a,b,m,mt=None,mb=None,skip=''):
        """a: 4 titik bawah, b: 4 titik atas. skip: 'b','t' dan '0'-'3' sisi."""
        c=sum((V(q) for q in list(a)+list(b)),V((0,0,0)))/8
        if 'b' not in skip: s.face(a,mb or m,c)
        if 't' not in skip: s.face(b,mt or m,c)
        for i in range(4):
            if str(i) not in skip: s.face([a[i],a[(i+1)%4],b[(i+1)%4],b[i]],m,c)
    def box(s,x0,x1,y0,y1,z0,z1,m,mt=None,mb=None,skip=''):
        q=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]; s.hexa([(*p,z0) for p in q],[(*p,z1) for p in q],m,mt,mb,skip)
    def beam(s,p,q,w,h,m,caps=False):
        p,q=V(p),V(q); d=(q-p).normalized(); r=d.cross(V((0,0,1))); r=V((1,0,0)) if r.length<1e-4 else r.normalized(); u=r.cross(d)
        o=[r*w/2*a+u*h/2*b for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; s.hexa([p+x for x in o],[q+x for x in o],m,skip='' if caps else 'bt')
    def cyl(s,p,q,r,m,n=12,r2=None,caps='t',mt=None):
        n=max(4,int(n*(1,.6,.4)[D])); p,q=V(p),V(q); r2=r if r2 is None else r2; d=(q-p).normalized(); a=d.cross(V((0,0,1))); a=V((1,0,0)) if a.length<1e-3 else a.normalized(); b=d.cross(a)
        A=[p+(a*math.cos(t)+b*math.sin(t))*r for t in[2*math.pi*i/n for i in range(n)]]; B=[q+(a*math.cos(t)+b*math.sin(t))*r2 for t in[2*math.pi*i/n for i in range(n)]]; c=(p+q)/2
        for i in range(n):
            j=(i+1)%n
            if r2>1e-4: s.face([A[i],A[j],B[j],B[i]],m,c)
            else: s.face([A[i],A[j],q],m,c)
        if 't' in caps and r2>1e-4: s.face(B,mt or m,c)
        if 'b' in caps: s.face(A,mt or m,c)
    def tube(s,pts,r,m,n=8):
        for a,b in zip(pts,pts[1:]): s.cyl(a,b,r,m,n,caps='tb')
    def prism(s,poly,z0,z1,m,mt=None,mb=None,bottom=False,top=True):
        A=sum(poly[i][0]*poly[(i+1)%len(poly)][1]-poly[(i+1)%len(poly)][0]*poly[i][1] for i in range(len(poly)))
        if A<0: poly=poly[::-1]
        if top: s.face([(*p,z1) for p in poly],mt or m)
        if bottom: s.face([(*p,z0) for p in poly][::-1],mb or m)
        for i in range(len(poly)):
            p,q=poly[i],poly[(i+1)%len(poly)]; s.face([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],m)
    def sheet(s,pts,mt,mb,t=.3,edge=None):
        """Kepingan bumbung: pts 3D permukaan atas."""
        s.up(pts,mt); lo=[V(p)-V((0,0,t)) for p in pts]; s.up(lo,mb,True)
        if edge:
            c=sum((V(p) for p in pts),V((0,0,0)))/len(pts)-V((0,0,t/2))
            for i in range(len(pts)): j=(i+1)%len(pts); s.face([pts[i],pts[j],lo[j],lo[i]],edge,c)
    def cbox(s,x0,x1,y0,y1,z0,z1): s.col.append([(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
    def chex(s,a,b): s.col.append([tuple(p) for p in list(a)+list(b)])
    def text(s,txt,font,size,org,xd,yd,m,ext=.08,align='CENTER'):
        key=(txt,font); xd,yd=V(xd).normalized(),V(yd).normalized(); nd=xd.cross(yd); org=V(org)
        if key not in _txt:
            c=bpy.data.curves.new('t','FONT'); c.body=txt; c.font=_font(font); c.size=1; c.resolution_u=2; c.extrude=.5; c.align_x=align; o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o)
            bpy.context.view_layer.update(); me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); _txt[key]=([v.co.copy() for v in me.vertices],[tuple(p.vertices) for p in me.polygons]); bpy.data.objects.remove(o)
        vs,fs=_txt[key]
        for f in fs: s.face([org+xd*vs[i].x*size+yd*vs[i].y*size+nd*vs[i].z*2*ext for i in f],m)
    def build(s,coll):
        vs=[];fs=[];uv=[];mi=[];names=[]
        for p,m,u in s.f:
            b=len(vs); vs+=[q-s.pivot for q in p]; fs.append(range(b,b+len(p))); uv+=u
            if m not in names: names.append(m)
            mi.append(names.index(m))
        me=bpy.data.meshes.new(s.name); me.from_pydata(vs,[],[list(f) for f in fs]); l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',[c for q in uv for c in q])
        for n in names: me.materials.append(bmat(n))
        me.polygons.foreach_set('material_index',mi)
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0008); bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(me); bm.free()
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(38)); me.validate()
        o=bpy.data.objects.new(s.name,me); o.location=s.pivot; o['kumpulan']=s.group; coll.objects.link(o); s.obj=o; return o
_txt={}; _f={}
def _font(n):
    if n not in _f: _f[n]=bpy.data.fonts.load(os.path.join(HERE,'fonts',n+'.ttf'))
    return _f[n]

class Fr:
    """Bingkai dinding: s sepanjang p0->p1, o ke luar (kanan arah jalan), z atas."""
    def __init__(f,p0,p1): f.p=V((*p0,0)); d=V((*p1,0))-f.p; f.L=d.length; f.d=d/f.L; f.n=V((f.d.y,-f.d.x,0))
    def __call__(f,s,o,z): q=f.p+f.d*s+f.n*o; return (q.x,q.y,z)
    def box(f,m,s0,s1,o0,o1,z0,z1,mt,skip='',**k):
        if s1-s0<1e-3 or z1-z0<1e-3: return
        q=[(s0,o0),(s1,o0),(s1,o1),(s0,o1)]; m.hexa([f(*a,z0) for a in q],[f(*a,z1) for a in q],mt,skip=skip,**k)

def rail(m,path,h=1.1,mt='KJ_Steel',post=1.5,n=4,col=True):
    """Susur tangan ikut laluan 3D."""
    for a,b in zip(path,path[1:]):
        a,b=V(a),V(b); L=(b-a).length
        if L<.05: continue
        up=V((0,0,1))
        if col: r=(b-a).cross(up).normalized()*.06; m.chex([a-r,b-r,b+r,a+r],[a-r+up*h,b-r+up*h,b+r+up*h,a+r+up*h])
        if D==2: continue
        k=max(1,round(L/(post*(1 if D==0 else 2))))
        for i in range(k+1):
            p=a+(b-a)*i/k; m.beam(p,p+up*h,.06,.06,mt)
        m.beam(a+up*h,b+up*h,.07,.05,mt)
        for i in range(n if D==0 else 1): q=up*(h*(i+.6)/(n+.4)); m.beam(a+q,b+q,.025,.025,mt)
