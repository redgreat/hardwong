"""Neutral 3MF geometry. No printer profile or slicing instructions."""
import trimesh as tm,numpy as np,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
import manifold3d as mf
from itertools import combinations
def package(file,items):
 geometry=[];build=[];boxes=[]
 for i,(part,x,y) in enumerate(items,1):
  m=tm.load_mesh(f'stl/{part}.stl')
  assert m.is_volume
  solid=mf.Manifold(mf.Mesh(m.vertices.astype('float32'),m.faces.astype('uint32')))
  assert len(solid.decompose())==1 and solid.volume()>0
  if part=='bezel':m.apply_transform(tm.transformations.rotation_matrix(np.pi,[1,0,0]))
  if part.startswith('button') or part=='usbcap':m.apply_transform(tm.transformations.rotation_matrix(-np.pi/2,[0,1,0]))
  m.apply_translation(np.array([x,y,0])-m.bounds[0])
  boxes.append(m.bounds)
  geometry.append(f'<object id="{i}" type="model" name="{part}_{i}"><mesh><vertices>')
  geometry.extend('<vertex x="%.6f" y="%.6f" z="%.6f"/>'%tuple(v) for v in m.vertices)
  geometry.append('</vertices><triangles>')
  geometry.extend('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(v) for v in m.faces)
  geometry.append('</triangles></mesh></object>')
  build.append(f'<item objectid="{i}"/>')
 for a,b in combinations(boxes,2):assert np.any(np.maximum(a[0],b[0])>np.minimum(a[1],b[1]))
 xml='<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><metadata name="Title">GNSSWong Pro Rev B 74 '+file+'</metadata><resources>'+''.join(geometry)+'</resources><build>'+''.join(build)+'</build></model>'
 dest=Path('print')/(file+'.3mf')
 with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
  z.writestr('_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
  z.writestr('3D/3dmodel.model',xml)
 with zipfile.ZipFile(dest) as z:
  assert z.testzip() is None
  for n in z.namelist(): ET.fromstring(z.read(n))
 print(dest,len(items),np.max(boxes,axis=(0,1)).round(2))

Path('print').mkdir(exist_ok=True)
package('01-housing',[('tray',12,12),('bezel',112,12)])
package('02-soft',[('usbcap',12,12)]+[('button'+str(i+1),12+i*12,40) for i in range(3)])
package('03-navigation',[('membrane',10,10),('gaiter',10,50),('function0',36,50),('function1',65,50),('stick',95,50),('stickCup',95,20),('rod0',107,20),('rod1',115,20)])
package('04-window-template',[('lens',12,12)])

