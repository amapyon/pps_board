import sys,hashlib,json
from pathlib import Path
old,new,prov,addition=map(Path,sys.argv[1:]);p=json.loads(prov.read_text());a=old.read_bytes();b=new.read_bytes();x=addition.read_bytes()
assert hashlib.sha256(a).hexdigest()==p['baseline_pcb_sha256'] and hashlib.sha256(b).hexdigest()==p['candidate_pcb_sha256']
assert a.endswith(b')\n') and b==a[:-2]+x+b')\n'
for key,token in [('added_segments',b'(segment '),('added_vias',b'(via '),('added_zones',b'(zone ')]:assert sum(l.lstrip().startswith(token) for l in x.splitlines())==p[key]
assert b'(layer "In1.Cu")' not in x, 'GND plane must remain free of tracks'
assert x.count(b'(layer "In2.Cu")')==13 and x.count(b'(layer "F.Cu")')==23
assert x.count(b'(layers "F.Cu" "B.Cu")')==p['added_vias']
print(f"Additions-only PASS: {p['added_segments']} segments, {p['added_vias']} vias, {p['added_zones']} unfilled zone")
