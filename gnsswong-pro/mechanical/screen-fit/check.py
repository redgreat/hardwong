import trimesh as tm,numpy as np
s=tm.load_scene('assembly.glb',process=False)
def bounds(prefix):
 v=np.vstack([v.vertices for k,v in s.geometry.items() if k.startswith(prefix)])[:,[0,2,1]]*1000+[56,42,11]
 return np.vstack([v.min(0),v.max(0)]).round(4)
def sep(a,b):return np.maximum(a[0]-b[1],b[0]-a[1])
lcd=bounds('COG');tail=bounds('OEM');ant=bounds('ADFGP');pcb=bounds(('PCB','SMD','J8','U4','J2','I-PEX'));cab=bounds('MHF');bat=bounds(('955565','reserve'))
for name,v in zip(['LCD','Tail','GNSS','Board with SMA','Coax','Cell with reserve'],[lcd,tail,ant,pcb,cab,bat]):print(name,v.tolist())
for a,b in [(lcd,ant),(tail,ant),(lcd,pcb),(tail,cab),(bat,pcb)]:
 print('separation by axis',sep(a,b));assert max(sep(a,b))>0
assert not any('APEM' in k for k in s.geometry)
