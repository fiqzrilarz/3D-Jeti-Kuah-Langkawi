"""Guna: python3 build.py <lod 0|1|2>   -> models/"""
import sys, os, math, json, time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy, core
from core import M, HERE, V
lod=int(sys.argv[1]) if len(sys.argv)>1 else 0; core.D=lod; T=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.unit_settings.system='METRIC'
import terminal, piers, land
terminal.terminal(); piers.north(); piers.middle(); piers.south(); land.mall(); land.lensb(); land.walkway(); land.site(); land.props()
OUT=os.path.join(HERE,'..','models'); os.makedirs(OUT,exist_ok=True); cols={}
def coll(n):
    if n not in cols: cols[n]=bpy.data.collections.new(n); sc.collection.children.link(cols[n])
    return cols[n]
stat={}; meshes={}; main=[]
for m in M.all:
    o=m.build(coll('KJ_'+m.group.replace(' ','')) if m.group!='Prop' else coll('KJ_PropSumber')); meshes[m.name]=(m,o)
    stat[m.name]=dict(tris=sum(len(p.vertices)-2 for p in o.data.polygons),mats=len(o.data.materials),group=m.group,size=[round(x,1) for x in o.dimensions],hulls=len(m.col))
    if m.group!='Prop': main.append(o)
inst=[]; cnt={}
for n,u,v,z,a,*sc_ in land.placements():
    src=meshes[n][1]; cnt[n]=cnt.get(n,0)+1; o=bpy.data.objects.new(f"{n.replace('SM_KJ_','KJ_')}_{cnt[n]:03d}",src.data); o.location=(u,v,z); o.rotation_euler[2]=math.radians(a); o.scale=[sc_[0] if sc_ else 1]*3; coll('KJ_Prop').objects.link(o); inst.append(o)
bpy.context.view_layer.update()
tot=sum(s['tris'] for s in stat.values() if s['group']!='Prop'); pt=sum(stat[n]['tris']*c for n,c in cnt.items())
print('LOD',lod,'seni bina',tot,'prop (instance)',pt); [print(f"  {k:26s}{v['tris']:8d} tris {v['mats']:3d} mat {v['hulls']:4d} ucx {v['size']}") for k,v in stat.items()]
json.dump(dict(lod=lod,arch=tot,props=pt,parts=stat,inst=cnt),open(f'{OUT}/stats_LOD{lod}.json','w'),indent=1)
def sel(obs): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active=obs[0]
def glb(path,obs): sel(obs); bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_yup=True,export_image_format='AUTO',export_apply=True,export_extras=True)
def ucx(m):
    r=[]
    for i,h in enumerate(m.col):
        me=bpy.data.meshes.new('u'); c=[V(p)-m.pivot for p in h]; n=len(c)//2; me.from_pydata(c,[],[list(range(n))[::-1],list(range(n,2*n))]+[[k,(k+1)%n,(k+1)%n+n,k+n] for k in range(n)])
        import bmesh; bm=bmesh.new(); bm.from_mesh(me); q=bmesh.ops.convex_hull(bm,input=bm.verts); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
        o=bpy.data.objects.new(f'UCX_{m.name}_{i+1:03d}',me); o.location=m.pivot; coll('KJ_Collision').objects.link(o); r.append(o)
    return r
if 'noexport' in sys.argv: sys.exit()
glb(f'{OUT}/JetiKuah_LOD{lod}.glb',main+inst)
if lod==0:
    U=sum((ucx(m) for m in M.all if m.group!='Prop'),[]); bpy.context.view_layer.update(); glb(f'{OUT}/JetiKuah_Collision.glb',U)
    for o in U: o.hide_set(False)
if 'fbx' in sys.argv:
    os.makedirs(f'{OUT}/fbx',exist_ok=True); suf='' if lod==0 else f'_LOD{lod}'
    for n,(m,o) in meshes.items():
        p=o.location.copy(); us=[c for c in bpy.data.objects if c.name.startswith('UCX_'+n+'_')] if lod==0 else []
        if lod==0 and not us: us=ucx(m)
        for x in[o]+us: x.location=(0,0,0)
        bpy.context.view_layer.update(); sel([o]+us); bpy.ops.export_scene.fbx(filepath=f'{OUT}/fbx/{n}{suf}.fbx',use_selection=True,apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',axis_forward='-Z',axis_up='Y',mesh_smooth_type='FACE',use_mesh_modifiers=False,path_mode='STRIP',bake_anim=False,object_types={'MESH'})
        for x in[o]+us: x.location=p
    if lod==0:
        json.dump(dict(unit='meter, Z atas, paksi Blender (X=ke darat, Y=utara tapak)',rotasi_utara_sebenar_deg=14.35,komponen=[dict(mesh=n,loc=[round(c,3) for c in m.pivot]) for n,(m,o) in meshes.items() if m.group!='Prop'],prop=[dict(mesh=a,loc=[round(b,2),round(c,2),round(d,2)],yaw=round(e,1),scale=(f[0] if f else 1)) for a,b,c,d,e,*f in land.placements()]),open(f'{OUT}/placement.json','w'))
if 'blend' in sys.argv:
    for c in('KJ_Collision','KJ_PropSumber'):
        if c in cols: cols[c].hide_viewport=cols[c].hide_render=True
    bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'{OUT}/JetiKuah.blend'),compress=True)
print('siap',round(time.time()-T,1),'s')
