import json, re, sys
raw = open(sys.argv[1], encoding='utf8', errors='ignore').read()
m = re.search(r'\{[\s\S]*"collisions"[\s\S]*\n\}', raw)
d = json.loads(m.group(0))
print('collisions:', d['n'])
seen = set()
for c in d.get('collisions', []):
    key = c['other'][:52]
    if key not in seen:
        seen.add(key)
        print(' ', c['type'], c['mine'][:30], 'vs', key)
