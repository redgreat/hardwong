import json, re, sys
raw = open(sys.argv[1], encoding='utf8', errors='ignore').read()
m = re.search(r'\{[\s\S]*\}', raw)
d = json.loads(m.group(0))
for v in d.get('out', []):
    print('%-26s @%-14s %-12s vs %-12s min=%s id=%s,%s' % (v['et'], str(v['pos']), v['o1'], v['o2'], v.get('min'), str(v.get('o1id'))[:12], str(v.get('o2id'))[:12]))
