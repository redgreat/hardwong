from pathlib import Path
import numpy as np,json,struct,sys,pickle
dst=Path(sys.argv[1]);dst.mkdir(exist_ok=True)
def mesh(name,v,f,color,part):
 nodes.append((name,np.array(v,float),np.array(f,int),color,part))
def box(n,x,y,z,w,l,h,col,grp):
 v=[[x+w*i,y+l*j,z+h*k] for k in (0,1) for j in (0,1) for i in (0,1)]
 faces=[]
 for a,b,c,d in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(2,6,7,3),(0,4,6,2)]:faces.extend([[a,b,c],[a,c,d]])
 mesh(n,v,faces,col,grp)
def cyl(n,x,y,z,r,h,col,grp):
 t=np.arange(64)*np.pi/32
 v=[[x+r*np.cos(a),y+r*np.sin(a),z+u] for u in (0,h) for a in t]
 f=[]
 for i in range(64):
  j=(i+1)%64;f.extend([[i,j,j+64],[i,j+64,i+64]])
  if 0<i<63:f.extend([[0,j,i],[64,64+i,64+j]])
 mesh(n,v,f,col,grp)
nodes=[]
for i,((tag,c),g) in enumerate(pickle.load(open('parts27.p','rb')).items()):
 v=np.vstack([v for v,f in g]);f=np.vstack([b+x for x,(_,b) in zip(np.cumsum([0]+[len(a) for a,b in g]),g)])
 v=v[:,[0,2,1]]+[8,6,7.5]
 if tag=='PCB':c=(22,100,78,255)
 mesh(tag+str(i),v,f[:,::-1],tuple(map(int,c)),1)
navy='203644';grey='667785';silver='becbd2';gold='daa339'
box('U4-envelope',72.05,36.2,9.115,19.9,23.6,2.4,silver,1)
box('J2-envelope',8.825,47.525,9.115,7.6,7.95,2.6,navy,1)
box('J8-reserve',46,55.5,9.115,24,5,2.5,grey,1)
box('Rear cover',0,0,0,154,82,2,navy,0)
for n,x,y,w,l in [('north',0,0,154,2),('right',152,2,2,78),('leftA',0,2,2,10),('leftB',0,24,2,56)]:
 box('Rim '+n,x,y,2,w,l,32,'7896aa35',0)
for i,(x,y) in enumerate([(2.3,2.3),(97.7,2.3),(18.425,55.1),(97.8,48.45)]):cyl('boss'+str(i+1),x+8,y+6,2,1.5,5.5,grey,0)
box('955565 cell',59,19,15,65,55,9.5,silver,2)
box('Cell label',61,21,24.5,61,51,.01,'819baf',2)
box('Cell swelling reserve',59,19,24.51,65,55,1.49,'ff844837',2)
box('COG frame',69,18,26.5,49.5,60,5.6,navy,3)
box('240x160 AA',72.94,22.03,32.10,34.62,51.94,.01,'bccf87',3)
for j,((tag,col),g) in enumerate(pickle.load(open('ant27.p','rb')).items()):
 g=[(v,f) for v,f in g if v[:,0].min()>=-25.01]
 if not g:continue
 v=np.vstack([a for a,b in g]);f=np.vstack([b+x for x,(_,b) in zip(np.cumsum([0]+[len(a) for a,b in g]),g)])
 v=v*[1,1,-1]+[30,42.385,20.5]
 print('Taoglas',v.min(0),v.max(0))
 mesh('ADFGP.50A.07.0100C body '+str(j),v,f[:,::-1],tuple(map(int,col)),4)
for j,((tag,c),g) in enumerate(pickle.load(open('apem27.p','rb')).items()):
 v=np.vstack([a for a,b in g]);f=np.vstack([b+x for x,(_,b) in zip(np.cumsum([0]+[len(a) for a,b in g]),g)])
 v=v*[1,1,-1]+[138,42.385,19.6]
 mesh('APEM IPR1SAD2',v,f[:,::-1],'3a4148',5)
for i,(x,y,w,l) in enumerate([(0,0,70.9,82),(109.6,0,16.4,82),(70.9,0,38.7,20),(70.9,76,38.7,6),(150,0,4,82),(126,0,24,32),(126,56,24,26)]):
 box('Clear lid '+str(i),x,y,34,w,l,2,'95dded24',6)
for i in range(64):
 t=np.arange(i,i+2)*np.pi/32
 a=np.stack([np.cos(t),np.sin(t)],axis=1)
 vv=np.vstack([np.stack([np.minimum(a[:,0]*6.8,6.1),a[:,1]*6.8],axis=1),a*12/np.max(abs(a),axis=1)[:,None]])+[138,44]
 v=[[x,y,z] for z in (34,36) for x,y in vv]
 mesh('Panel opening '+str(i),v,[[0,1,2],[2,1,3],[4,6,5],[6,7,5],[0,4,1],[1,4,5]],'95dded24',6)

import layout,trimesh as tm
def B(n,x,y,z,w,l,h,c,g,a,axis='y'):
 m=tm.creation.box([w,l,h]);m.apply_transform(tm.transformations.rotation_matrix(np.deg2rad(a),[1,0,0] if axis=='y' else [0,-1,0]))
 mesh(n,m.vertices+[x,y,z],m.faces,c,g)
layout.parts(B)
v,f=json.load(open('plug.json'))
mesh('I-PEX 20351 R7',v,f,'eab349',4)
for p,q in zip(layout.path,layout.path[1:]):
 m=tm.creation.cylinder(.685,segment=np.array([p,q]))
 mesh('MHF I coax',m.vertices,m.faces,'cb5527',4)
def write(exp):
 doc={'asset':{'version':'2.0','generator':'GNSSWong Pro fit study'},'scene':0,'scenes':[{'nodes':list(range(7))}],'nodes':[{'name':n,'children':[]} for n in ['01 Rear shell','02 KiCad PCB','03 Battery','04 COG','05 GNSS','06 Latch','07 Clear lid']],'materials':[],'bufferViews':[],'accessors':[],'meshes':[]}
 blob=bytearray()
 def acc(a,t,m):
  j=len(doc['accessors']);doc['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=a.nbytes))
  doc['accessors'].append(dict(bufferView=j,componentType=t,count=len(a),type=m,min=np.atleast_1d(a.min(axis=0)).tolist(),max=np.atleast_1d(a.max(axis=0)).tolist()))
  blob.extend(a.tobytes());return j
 for i,(n,v,f,c,part) in enumerate(nodes):
  if not len(f):continue
  c=bytes.fromhex(c) if isinstance(c,str) else c
  color=[(u/255)**2.2 for u in c[:3]]+[c[3]/255 if len(c)==4 else 1.]
  mat=len(doc['materials']);doc['materials'].append(dict(name=n,doubleSided=True,alphaMode='BLEND' if color[3]<1 else 'OPAQUE',pbrMetallicRoughness=dict(baseColorFactor=color,metallicFactor=.1,roughnessFactor=.62)))
  p=v[:,[0,2,1]]-np.array([77,18,41]);p[:,1]+=exp*[0,22,44,68,49,52,90][part]
  doc['nodes'][part]['children'].append(len(doc['nodes']));doc['nodes'].append(dict(name=n,mesh=len(doc['meshes'])))
  doc['meshes'].append(dict(name=n,primitives=[dict(attributes=dict(POSITION=acc((p/1000).astype('<f4'),5126,'VEC3')),indices=acc(f[:,::-1].flatten().astype('<u4'),5125,'SCALAR'),material=mat)]))
 doc['buffers']=[dict(byteLength=len(blob))]
 b=json.dumps(doc).encode();b+=b' '*(-len(b)%4)
 (dst/('exploded.glb' if exp else 'assembly.glb')).write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(b)+len(blob),len(b),0x4e4f534a)+b+struct.pack('<II',len(blob),0x004e4942)+blob)
write(0);write(1)
import trimesh as tm
for f in dst.glob('*.glb'):
 s=tm.load_scene(f,process=False);print(f,len(s.geometry),s.bounds)
