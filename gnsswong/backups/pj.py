import json, re, sys
raw = open(sys.argv[1], encoding='utf8', errors='ignore').read()
m = re.search(r'\[[\s\S]*\]', raw)
arr = json.loads(m.group(0))
for o in arr:
    print(o)
