import re,collections,sys
from pathlib import Path
def read(f):
 s=Path(f).read_text('utf8');r=collections.defaultdict(list)
 for a in re.findall(r'\n\t\((?:segment|via|arc)\s.*?\n\t\)',s,re.S):
  n=re.search(r'\(net "(.*?)"',a)[1]
  if 'RF' in n or 'ANT' in n or 'GNSS_BIAS' in n or n=='LTE_RF':
   r[n].append(re.findall(r'\((?:start|end|at|width|layer|layers|drill|size|uuid) ([^)]+)',a))
 return {k:sorted(v) for k,v in r.items()}
a=read('../test_route.kicad_pcb');b=read('power_rev.kicad_pcb')
for k in a:print(k,len(a[k]),a[k]==b[k])
assert a==b
