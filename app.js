import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {Sky} from 'three/addons/objects/Sky.js';
import {Water} from 'three/addons/objects/Water.js';
const $=i=>document.getElementById(i), stage=$('stage'), info=$('info');
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches, small=matchMedia('(max-width:820px),(pointer:coarse)').matches;
// koordinat model: x = ke darat, y = utara tapak, z = atas  ->  three: (x, z, -y)
const P=(x,y,z)=>new T.Vector3(x,z,-y);
const VIEWS=[['Fasad laut',[-62,-28,7],[0,-55,9],48],['Udara',[-150,95,85],[35,-25,0],46],['Prow',[-31.7,-12.8,4.1],[-5,-46.6,10.6],55],['Pier utara',[-128,56,7],[-55,76,5],48],['Ponton',[-150,28,13],[-85,0,3],48],['Pier selatan',[-140,-58,17],[-70,-104,3],50],['Jetty Point',[196,74,22],[142,22,6],52],['Kaunter tiket',[250,-52,9],[208,-22,6],52],['Pelan atas',[60,-31,330],[60,-30,0],56]];
const WALKS=[['Pier tengah',[-33,0.4],[-80,1]],['Dek terminal',[0.3,30],[0.2,-50]],['Parkir',[262,-30],[205,-16]]];
const PARTS={SM_KJ_Terminal:'Terminal feri',SM_KJ_Pier_Utara:'Pier utara',SM_KJ_Pier_Tengah:'Pier tengah',SM_KJ_Pier_Selatan:'Pier selatan',SM_KJ_JettyPoint:'Jetty Point',SM_KJ_KaunterTiket:'Kaunter tiket',SM_KJ_LaluanParkir:'Laluan bertutup',SM_KJ_Tapak:'Jalan dan tapak',SM_KJ_TembokLaut:'Tembok laut',SM_KJ_Bukit:'Bukit selatan',SM_KJ_JambatanTaman:'Jambatan taman',SM_KJ_PapanAlu:'Papan alu-aluan'};
const PROPS={Feri:'Feri',Kereta:'Kereta',Pokok:'Pokok',TiangLampu:'Tiang lampu',Pasu:'Pasu bunga'};
const GLOW={KJ_Glass:[0xffc987,.42],KJ_SignWhite:[0xffffff,1.3],KJ_SignBlue:[0x2f7dff,2.2],KJ_Lamp:[0xffdca0,3],KJ_HullGlass:[0xffc987,.3],KJ_Fabric:[0xffd9a0,.10],KJ_Soffit:[0xffcf94,.16]};
const TIMES={Siang:{el:44,az:304,sun:0xfff0d8,si:5.2,env:.34,sky:[1.2,.75,.003,.78],fog:0xa9cbe0,exp:.50,water:0x0f8a78},Petang:{el:7,az:262,sun:0xffa765,si:4.2,env:.42,sky:[5,2.0,.006,.82],fog:0xd8ae90,exp:.60,water:0x2c6f68},Malam:{el:-6,az:262,sun:0x8fb0e8,si:1.1,env:.75,sky:null,fog:0x0c1a2c,exp:.95,water:0x05202a}};

const R=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'}); R.setPixelRatio(Math.min(devicePixelRatio,small?1.5:2));
R.shadowMap.enabled=true; R.shadowMap.type=T.PCFSoftShadowMap; R.shadowMap.autoUpdate=false; R.toneMapping=T.ACESFilmicToneMapping; stage.prepend(R.domElement); R.domElement.tabIndex=0; R.domElement.setAttribute('aria-label','Model 3D. Seret untuk pusing.');
const S=new T.Scene(), C=new T.PerspectiveCamera(48,1,.15,9000); S.fog=new T.Fog(0xa9cbe0,900,5200);
const O=new OrbitControls(C,R.domElement); O.enableDamping=!calm; O.maxPolarAngle=Math.PI*.497; O.minDistance=3; O.maxDistance=900; O.autoRotateSpeed=.5;
const sun=new T.DirectionalLight(0xffffff,3); sun.castShadow=true; sun.shadow.mapSize.setScalar(small?2048:4096); Object.assign(sun.shadow.camera,{left:-235,right:235,top:200,bottom:-200,near:50,far:900}); sun.shadow.bias=-.0004; sun.shadow.normalBias=.18; sun.target.position.copy(P(70,-20,0)); S.add(sun,sun.target);
const hemi=new T.HemisphereLight(0xcfe6ff,0x8a8468,.55); S.add(hemi);
const sky=new Sky(); sky.scale.setScalar(8000); S.add(sky); const skyC=new Sky(); skyC.scale.setScalar(8000); const envS=new T.Scene(); envS.add(skyC); const pm=new T.PMREMGenerator(R); let envT;
// normal air tileable (jumlah gelombang sinus berkala)
const N=256, nd=new Uint8Array(N*N*4), W=[]; let sd=3; const rnd=()=>(sd=(sd*16807)%2147483647)/2147483647;
for(let i=0;i<46;i++){const k=1+Math.floor(rnd()**1.6*22),a=rnd()*6.283,kx=Math.round(k*Math.cos(a)),ky=Math.round(k*Math.sin(a)); W.push([kx,ky,rnd()*6.283,1/Math.max(2,Math.hypot(kx,ky))**.75])}
for(let y=0;y<N;y++)for(let x=0;x<N;x++){let dx=0,dy=0;for(const[a,b,p,h]of W){const c=Math.cos((a*x+b*y)/N*6.283+p)*h*.17;dx+=a*c*.3;dy+=b*c*.3}const l=Math.hypot(dx,dy,1),i=(y*N+x)*4;nd[i]=(dx/l*.5+.5)*255;nd[i+1]=(dy/l*.5+.5)*255;nd[i+2]=(1/l*.5+.5)*255;nd[i+3]=255}
const wn=new T.DataTexture(nd,N,N); wn.wrapS=wn.wrapT=T.RepeatWrapping; wn.magFilter=T.LinearFilter; wn.minFilter=T.LinearMipmapLinearFilter; wn.generateMipmaps=true; wn.needsUpdate=true;
const sea=new Water(new T.PlaneGeometry(9000,9000),{textureWidth:small?256:768,textureHeight:small?256:768,waterNormals:wn,sunDirection:new T.Vector3(0,1,0),sunColor:0xffffff,waterColor:0x0c6b5e,distortionScale:.9,fog:true}); sea.rotation.x=-Math.PI/2; sea.material.uniforms.size.value=5; sea.material.fragmentShader=sea.material.fragmentShader.replace('float rf0 = 0.3;','float rf0 = 0.035;').replace('max( 0.0, dot( surfaceNormal, eyeDirection ) ) * waterColor','( .5 + .5 * max( 0.0, dot( surfaceNormal, eyeDirection ) ) ) * waterColor'); S.add(sea);
const seaL=new T.Mesh(new T.PlaneGeometry(9000,9000),new T.MeshStandardMaterial({color:0x1b7a6c,roughness:.22,normalMap:wn.clone()})); seaL.material.normalMap.repeat.set(500,500); seaL.material.normalMap.needsUpdate=true; seaL.material.normalScale.setScalar(.5); seaL.rotation.x=-Math.PI/2; seaL.visible=false; S.add(seaL);
// pulau & bukit jauh (latar sahaja, bukan sebahagian aset)
const hillM=new T.MeshLambertMaterial({color:0x3f5f4a});
for(const[a0,a1,d,h,s]of[[20,150,1500,120,1],[-35,25,1900,170,2],[165,205,2300,140,3],[235,262,2600,110,4],[285,310,2100,95,5]]){const n=70,p=[],ix=[];for(let i=0;i<=n;i++){const t=i/n,a=(a0+(a1-a0)*t)*Math.PI/180,e=Math.min(1,Math.sin(Math.PI*t)*2.2),z=e*h*(.45+.3*Math.sin(t*9+s)+.18*Math.sin(t*23+s*2)+.07*Math.sin(t*61))+1;p.push(d*Math.cos(a),-3,-d*Math.sin(a),(d+260)*Math.cos(a),z*.75,-(d+260)*Math.sin(a),(d+460)*Math.cos(a),z,-(d+460)*Math.sin(a));if(i<n){const q=i*3;for(const o of[0,1])ix.push(q+o,q+o+1,q+o+3,q+o+1,q+o+4,q+o+3)}}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();const m=new T.Mesh(g,hillM);hillM.side=T.DoubleSide;S.add(m)}

let time='Siang', lod=0, wire=false, hq=!small, walk=null, dirty=60;
const cache={}, hide=new Set(); let root=null; const mats=new Map();
function light(n){time=n;const t=TIMES[n],e=t.el*Math.PI/180,a=t.az*Math.PI/180,d=new T.Vector3(Math.cos(e)*Math.sin(a),Math.sin(e),-Math.cos(e)*Math.cos(a)),night=n==='Malam';
 const L=night?new T.Vector3(-.5,.75,-.3).normalize():d; sun.position.copy(sun.target.position).addScaledVector(L,480); sun.color.set(t.sun); sun.intensity=t.si; hemi.intensity=night?.8:.75; hemi.color.set(night?0x5d7fb5:0xe4ecf0);
 sky.visible=!night; S.background=night?new T.Color(0x0a1626):null; for(const k of[sky,skyC]){const u=k.material.uniforms;if(t.sky){u.turbidity.value=t.sky[0];u.rayleigh.value=t.sky[1];u.mieCoefficient.value=t.sky[2];u.mieDirectionalG.value=t.sky[3]}u.sunPosition.value.copy(d)}
 envT?.dispose(); if(night){const s=new T.Scene();s.background=new T.Color(0x1b2f4d);envT=pm.fromScene(s)}else envT=pm.fromScene(envS); S.environment=envT.texture; S.environmentIntensity=t.env;
 S.fog.color.set(t.fog); R.toneMappingExposure=t.exp; const u=sea.material.uniforms; u.sunDirection.value.copy(L); u.sunColor.value.set(t.sun).multiplyScalar(night?.25:.7); u.waterColor.value.set(t.water); seaL.material.color.set(night?0x0a2a33:0x1b7a6c); hillM.color.set(night?0x0f1d26:0x3f5f4a);
 for(const m of mats.values()){const g=GLOW[m.name];if(g){m.emissive.set(g[0]);m.emissiveIntensity=night?g[1]:n==='Petang'?g[1]*.16:0}} R.shadowMap.needsUpdate=true; dirty=30; press('times',n)}
async function grab(f,on){const r=await fetch(f); if(!r.ok) throw Error(f+' '+r.status); const tot=+r.headers.get('content-length')||0,rd=r.body.getReader(),ch=[];let n=0;for(;;){const{done,value}=await rd.read();if(done)break;ch.push(value);n+=value.length;on?.(n,tot)}return new Blob(ch)}
const files={}; const file=(f,on)=>files[f]??=grab(f,on).catch(e=>{delete files[f];throw e});
async function model(l){if(cache[l])return cache[l]; const b=await file(`models/JetiKuah_LOD${l}.glb`,(n,t)=>{const mb=(n/1048576).toFixed(1);if(!$('lt')){info.textContent=`Memuatkan LOD ${l}, ${mb} MB`;return}$('lt').textContent=t>=n?`Memuatkan model, ${mb} daripada ${(t/1048576).toFixed(1)} MB`:`Memuatkan model, ${mb} MB`;$('bar').firstChild.style.width=(t>=n?n/t*100:Math.min(95,n/105000))+'%'});
 const g=await new GLTFLoader().parseAsync(await b.arrayBuffer(),''); g.scene.updateMatrixWorld(true); const out=new T.Group(), inst=new Map(), parts={};
 const fix=m=>{const k=l+m.name;if(!mats.has(k)){mats.set(k,m);for(const t of[m.map,m.normalMap,m.roughnessMap])if(t)t.anisotropy=8;m.wireframe=wire;if(/Fabric|Foliage|Palm/.test(m.name))m.shadowSide=T.DoubleSide}return mats.get(k)};
 g.scene.traverse(o=>{if(!o.isMesh)return;const m=fix(o.material);let q=o;while(q.parent&&q.parent!==g.scene)q=q.parent;
  if(PARTS[q.name]){const n=(parts[q.name]??=new T.Group());n.name=q.name;const x=new T.Mesh(o.geometry,m);x.applyMatrix4(o.matrixWorld);x.castShadow=!/Tapak|Bukit/.test(q.name);x.receiveShadow=true;n.add(x)}
  else{const k=o.geometry.uuid+m.name;if(!inst.has(k))inst.set(k,{g:o.geometry,m,l:[],n:Object.keys(PROPS).find(p=>q.name.includes(p))||'Pasu'});inst.get(k).l.push(o.matrixWorld.clone())}});
 for(const i of inst.values()){const x=new T.InstancedMesh(i.g,i.m,i.l.length);i.l.forEach((m,j)=>x.setMatrixAt(j,m));x.castShadow=x.receiveShadow=true;x.computeBoundingSphere();const n=(parts['P_'+i.n]??=new T.Group());n.name='P_'+i.n;n.add(x)}
 for(const n in parts)out.add(parts[n]); out.userData.parts=parts; for(const n in parts)parts[n].userData.tris=parts[n].children.reduce((s,x)=>s+x.geometry.index.count/3*(x.count??1),0); return cache[l]=out}
let want=0;async function setLod(l){want=l;press('lods','LOD '+l);info.textContent='Memuatkan LOD '+l+'…';try{const m=await model(l);if(want!==l)return;if(root)S.remove(root);root=m;lod=l;S.add(m);vis();light(time);list();stat()}catch(e){if(want!==l)return;if(root){want=lod;press('lods','LOD '+lod)}info.textContent='LOD '+l+' gagal dimuatkan. Cuba tekan sekali lagi.';if(!root&&$('lt'))$('lt').textContent='Model gagal dimuatkan. Muat semula halaman untuk cuba lagi.';throw e}}
function vis(){for(const n in root.userData.parts)root.userData.parts[n].visible=!hide.has(n);R.shadowMap.needsUpdate=true;dirty=20}
const fmt=n=>Math.round(n).toLocaleString('ms-MY');
function stat(){let t=0;for(const n in root.userData.parts)if(!hide.has(n))t+=root.userData.parts[n].userData.tris;if(!walk)info.textContent=`LOD ${lod}: ${fmt(t)} segi tiga`}
function list(){const p=root.userData.parts,b=$('parts');b.replaceChildren(...[...Object.entries(PARTS),...Object.entries(PROPS).map(([k,v])=>['P_'+k,v])].filter(([k])=>p[k]).map(([k,v])=>{const r=document.createElement('div');r.className='r';const l=document.createElement('label'),c=document.createElement('input');c.type='checkbox';c.id='c_'+k;c.checked=!hide.has(k);c.setAttribute('aria-label','Papar '+v);c.onchange=()=>{c.checked?hide.delete(k):hide.add(k);vis();stat()};l.append(c);const u=document.createElement('button');u.textContent=v;u.onclick=()=>focus(k,v);const s=document.createElement('small');s.textContent=fmt(p[k].userData.tris)+' tri';r.append(l,u,s);return r}))}
function focus(k,v){endWalk();hide.delete(k);vis();list();const b=new T.Box3().setFromObject(root.userData.parts[k]),c=b.getCenter(new T.Vector3()),z=b.getSize(new T.Vector3()),r=Math.max(z.x,z.z,z.y)*.95+8,d=C.position.clone().sub(O.target).setY(0).normalize();fly(c.clone().add(d.multiplyScalar(r)).setY(c.y+r*.5),c,46);info.textContent=`${v}: ${z.x.toFixed(1)} × ${z.z.toFixed(1)} × ${z.y.toFixed(1)} m`}
let F=null; function fly(p,t,f){if(calm){C.position.copy(p);O.target.copy(t);C.fov=f;C.updateProjectionMatrix();O.update();return}F={a:C.position.clone(),b:p,c:O.target.clone(),d:t,f0:C.fov,f1:f,t:0}}
function press(g,n){for(const b of $(g).children)b.setAttribute('aria-pressed',b.textContent===n)}
function btns(g,ns,fn){$(g).append(...ns.map(n=>{const b=document.createElement('button');b.textContent=n;b.setAttribute('aria-pressed','false');b.onclick=()=>fn(n);return b}))}
const portrait=()=>Math.max(1,1.25/C.aspect);
function view(n,snap){endWalk();const v=VIEWS.find(x=>x[0]===n),t=P(...v[2]);let p=P(...v[1]);if(C.aspect<1.25)p=t.clone().add(p.sub(t).multiplyScalar(Math.min(1.7,portrait())));p.y=Math.max(p.y,2.6);if(snap){C.position.copy(p);O.target.copy(t);C.fov=v[3];C.updateProjectionMatrix();O.update()}else fly(p,t,v[3]);press('views',n);if(root)stat()}
btns('views',VIEWS.map(v=>v[0]),n=>view(n)); btns('times',Object.keys(TIMES),light); btns('lods',['LOD 0','LOD 1','LOD 2'],n=>setLod(+n[4]).catch(()=>{}));
// ---- jalan kaki di atas mesh collision sebenar
let col=null; const colG=new T.Group(); colG.visible=false; S.add(colG); const ray=new T.Raycaster(), dn=new T.Vector3(0,-1,0), key={};
async function loadCol(){if(col)return;const g=await new GLTFLoader().parseAsync(await(await file('models/JetiKuah_Collision.glb')).arrayBuffer(),'');const m=new T.MeshBasicMaterial({color:0xff5a36,wireframe:true}),h=new T.MeshBasicMaterial({side:T.DoubleSide});g.scene.updateMatrixWorld(true);col=[];const L=[];g.scene.traverse(o=>{if(o.isMesh)L.push(o)});for(const o of L){const x=new T.Mesh(o.geometry,h);x.applyMatrix4(o.matrixWorld);x.updateMatrixWorld(true);x.geometry.computeBoundingSphere();x.userData.b=new T.Box3().setFromObject(x);col.push(x);const w=new T.Mesh(o.geometry,m);w.applyMatrix4(o.matrixWorld);colG.add(w)}}
function near(p,r){return col.filter(x=>{const b=x.userData.b;return p.x>b.min.x-r&&p.x<b.max.x+r&&p.z>b.min.z-r&&p.z<b.max.z+r})}
function floor(p){ray.set(new T.Vector3(p.x,p.y+.55,p.z),dn);ray.near=0;ray.far=6;const h=ray.intersectObjects(near(p,.1),false)[0];return h?h.point.y:null}
btns('walks',WALKS.map(w=>w[0]),async n=>{const b=[...$('walks').children].find(x=>x.textContent===n);b.disabled=true;try{await loadCol()}catch{info.textContent='Mod jalan gagal dimuatkan. Cuba sekali lagi.';b.disabled=false;return}b.disabled=false;const w=WALKS.find(x=>x[0]===n);F=null;walk={p:P(w[1][0],w[1][1],2.6),yaw:0,pit:0};const f=floor(walk.p);walk.p.y=f??2.5;const d=P(w[2][0],w[2][1],0).sub(P(w[1][0],w[1][1],0));walk.yaw=Math.atan2(-d.x,-d.z);O.enabled=false;C.fov=68;C.updateProjectionMatrix();document.body.classList.add('walk');press('walks',n);press('views','');info.textContent='Mod jalan: WASD, seret untuk pandang';R.domElement.focus()});
function endWalk(){if(!walk)return;const d=new T.Vector3(0,0,-1).applyQuaternion(C.quaternion);O.target.copy(C.position).addScaledVector(d,25);walk=null;O.enabled=true;C.fov=48;C.updateProjectionMatrix();document.body.classList.remove('walk');press('walks','');stat()}
addEventListener('keydown',e=>{if(e.key==='Escape')endWalk();if(!walk)return;const k=e.key.toLowerCase();key[k]=1;if(k.startsWith('arrow'))e.preventDefault()});addEventListener('keyup',e=>key[e.key.toLowerCase()]=0);addEventListener('blur',()=>{for(const k in key)key[k]=0});
for(const[i,k]of[['kw','w'],['ka','a'],['ks','s'],['kd','d']]){$(i).onpointerdown=e=>{e.preventDefault();key[k]=1;e.target.setPointerCapture(e.pointerId)};$(i).onpointerup=$(i).onpointercancel=()=>key[k]=0;$(i).oncontextmenu=e=>e.preventDefault()}
let drag=null;const cv=R.domElement;cv.addEventListener('pointerdown',e=>{F=null;if(walk){drag=[e.clientX,e.clientY];cv.setPointerCapture(e.pointerId)}});cv.addEventListener('pointermove',e=>{if(walk&&drag){walk.yaw+=(drag[0]-e.clientX)*.0042;walk.pit=Math.max(-1.3,Math.min(1.3,walk.pit+(drag[1]-e.clientY)*.0042));drag=[e.clientX,e.clientY]}});cv.addEventListener('pointerup',()=>drag=null);cv.addEventListener('wheel',()=>F=null,{passive:true});
function step(dt){const f=(key.w||key.arrowup?1:0)-(key.s||key.arrowdown?1:0),r=(key.d||key.arrowright?1:0)-(key.a||key.arrowleft?1:0),v=(key.shift?7:3.2)*dt;
 if(f||r){const d=new T.Vector3(r,0,-f).normalize().applyAxisAngle(new T.Vector3(0,1,0),walk.yaw);for(const g of[0,.45,-.45,.95,-.95]){const u=d.clone().applyAxisAngle(new T.Vector3(0,1,0),g),L=v*Math.cos(g),q=walk.p.clone().addScaledVector(u,L),nb=near(walk.p,v+.6);let hit=false;for(const h of[.75,1.5]){ray.set(walk.p.clone().setY(walk.p.y+h),u);ray.near=0;ray.far=.35+L;if(ray.intersectObjects(nb,false).length){hit=true;break}}if(hit)continue;const y=floor(q);if(y===null||y<walk.p.y-1.2||y<.3)continue;q.y=y;walk.p.copy(q);break}}
 C.position.lerp(new T.Vector3(walk.p.x,walk.p.y+1.65,walk.p.z),Math.min(1,dt*18));C.rotation.set(walk.pit,walk.yaw,0,'YXZ')}
// ---- togol
const tog=(i,fn)=>$(i).onclick=()=>{const v=$(i).getAttribute('aria-pressed')!=='true';$(i).setAttribute('aria-pressed',v);fn(v)};
tog('wire',v=>{wire=v;for(const m of mats.values())m.wireframe=v});tog('spin',v=>O.autoRotate=v);tog('hq',v=>{hq=v;water()});tog('colv',async v=>{try{await loadCol()}catch{return}colG.visible=v});
const water=()=>{sea.visible=hq;seaL.visible=!hq}; water(); $('hq').setAttribute('aria-pressed',hq);
const tab=n=>{for(let i=0;i<4;i++){$('t'+i).setAttribute('aria-selected',i===n);$('p'+i).hidden=i!==n}};for(let i=0;i<4;i++)$('t'+i).onclick=()=>tab(i);tab(0);
// ---- muat turun
const DL=[['JetiKuah_LOD0.glb','LOD 0, perincian penuh'],['JetiKuah_LOD1.glb','LOD 1, jarak sederhana'],['JetiKuah_LOD2.glb','LOD 2, jarak jauh'],['JetiKuah_Collision.glb','Mesh collision']];
$('dls').append(...DL.map(([f,t])=>{const a=document.createElement('a');a.className='dl';a.href='models/'+f;a.download=f;a.textContent=t;return a}));
for(const l of[0,1,2])fetch(`models/stats_LOD${l}.json`).then(r=>r.json()).then(s=>{const a=document.createElement('dt'),b=document.createElement('dd');a.textContent=`LOD ${l} seni bina dan tapak`;b.textContent=fmt(s.arch);a.style.order=b.style.order=l;$('tri').append(a,b)}).catch(()=>{});
// ---- gelung render
const size=()=>{const w=stage.clientWidth,h=stage.clientHeight;if(!w||!h)return;R.setSize(w,h,false);C.aspect=w/h;C.updateProjectionMatrix()};const ro=new ResizeObserver(size);ro.observe(stage);size();
let last=performance.now();function loop(n){const dt=Math.min(.05,(n-last)/1000);last=n;if(F){F.t=Math.min(1,F.t+dt/1.5);const k=F.t<.5?4*F.t**3:1-(-2*F.t+2)**3/2;C.position.lerpVectors(F.a,F.b,k);O.target.lerpVectors(F.c,F.d,k);C.fov=F.f0+(F.f1-F.f0)*k;C.updateProjectionMatrix();if(F.t===1)F=null}
 if(walk)step(dt);else O.update(dt);if(C.position.y<.8)C.position.y=.8;if(!calm)sea.material.uniforms.time.value+=dt*.55;R.render(S,C)}
light('Siang');view('Fasad laut',true);
press('times','Siang');setLod(small?1:0).then(()=>{$('load').remove();R.setAnimationLoop(loop);window.__ok=1},()=>{});
window.__kj={step,C,O,R,walk:()=>walk,key,cache};
