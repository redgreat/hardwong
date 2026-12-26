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
for i,((tag,c),g) in enumerate(pickle.load(open('../../source/parts27.p','rb')).items()):
 v=np.vstack([v for v,f in g]);f=np.vstack([b+x for x,(_,b) in zip(np.cumsum([0]+[len(a) for a,b in g]),g)])
 v=v[:,[0,2,1]]+[8,6,7.5]
 if tag=='PCB':c=(22,100,78,255)
 mesh(tag+str(i),v,f[:,::-1],tuple(map(int,c)),1)
navy='203644';grey='667785';silver='becbd2';gold='daa339'
box('U4-envelope',72.05,36.2,9.115,19.9,23.6,2.4,silver,1)
box('J2-envelope',8.825,47.525,9.115,7.6,7.95,2.6,navy,1)
for j,((tag,col),g) in enumerate(pickle.load(open('../../source/ant27.p','rb')).items()):
 g=[(v,f) for v,f in g if v[:,0].min()>=-25.01]
 if not g:continue
 v=np.vstack([a for a,b in g]);f=np.vstack([b+x for x,(_,b) in zip(np.cumsum([0]+[len(a) for a,b in g]),g)])
 v=v*[1,1,-1]+[30,42.385,20.5]
 print('Taoglas',v.min(0),v.max(0))
 mesh('ADFGP.50A.07.0100C body '+str(j),v,f[:,::-1],tuple(map(int,col)),4)
for j,((tag,c),g) in enumerate(pickle.load(open('../../source/apem27.p','rb')).items()):
 v=np.vstack([a for a,b in g]);f=np.vstack([b+x for x,(_,b) in zip(np.cumsum([0]+[len(a) for a,b in g]),g)])
 v=v*[1,1,-1]+[78,38.385,19.6]
 v=np.column_stack((v[:,0],v[:,2]+35.5,64.65-v[:,1]))
 mesh('APEM IPR1SAD2',v,f[:,::-1],'3a4148',5)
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

for name,c,g in [('base','304658',0),('deck','81939e',2),('boot','d37925',0),('stem','ffa84b',0),('stopper','197d81',0),('seal','e57937',0),('lid','254458',6),('lens','91b8c142',6)]:
 obj=tm.load_mesh('../stl/'+name+'.stl')
 for i in range(6 if name=='stem' else 1):
  mesh(name+str(i),obj.vertices*[1,-1,1]+[11.5*i,0,0],obj.faces[:,::-1],c,g)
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
  p=v[:,[0,2,1]]-np.array([85,15,43]);p[:,1]+=exp*[0,27,27,53,52,69,91][part]
  doc['nodes'][part]['children'].append(len(doc['nodes']));doc['nodes'].append(dict(name=n,mesh=len(doc['meshes'])))
  doc['meshes'].append(dict(name=n,primitives=[dict(attributes=dict(POSITION=acc((p/1000).astype('<f4'),5126,'VEC3')),indices=acc(f[:,::-1].flatten().astype('<u4'),5125,'SCALAR'),material=mat)]))
 doc['buffers']=[dict(byteLength=len(blob))]
 b=json.dumps(doc).encode();b+=b' '*(-len(b)%4)
 (dst/('exploded.glb' if exp else 'assembly.glb')).write_bytes(struct.pack('<4sIIII',b'glTF',2,28+len(b)+len(blob),len(b),0x4e4f534a)+b+struct.pack('<II',len(blob),0x004e4942)+blob)
write(0);write(1)
import trimesh as tm
for f in dst.glob('*.glb'):
 s=tm.load_scene(f,process=False);print(f,len(s.geometry),s.bounds)
