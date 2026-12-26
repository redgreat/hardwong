from pathlib import Path
import trimesh as tm
for f in Path('stl').glob('*.stl'):
 a=tm.load_mesh(f);print(f.name,len(a.faces),a.is_volume,a.euler_number,a.bounds.round(2).tolist())

