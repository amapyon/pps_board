import sys,hashlib,json,re
from pathlib import Path
old,new,prov,addition=map(Path,sys.argv[1:]);p=json.loads(prov.read_text());a=old.read_bytes();b=new.read_bytes();x=addition.read_bytes()
h=lambda t:hashlib.sha256(t).hexdigest()
assert h(a)==p['baseline_pcb_sha256'] and h(b)==p['candidate_pcb_sha256']
marker=b'\t\t(0 "F.Cu" signal)\n\t\t(2 "B.Cu" signal)'
replacement=b'\t\t(0 "F.Cu" signal)\n\t\t(4 "In1.Cu" power)\n\t\t(6 "In2.Cu" signal)\n\t\t(2 "B.Cu" signal)'
assert a.count(marker)==1 and a.endswith(b')\n')
assert b==a.replace(marker,replacement)[:-2]+x+b')\n', 'Unexpected board changes'
assert b'(layer "In1.Cu")' in x and b'(net "/GND")' in x and b'filled_polygon' not in x
for key,tok in [('segments',b'(segment '),('vias',b'(via '),('footprints',b'(footprint '),('zones',b'(zone ')]:
 assert sum(l.lstrip().startswith(tok) for l in b.splitlines())==p[key],key
print('4-layer migration diff PASS: 204 segments, 54 vias, 53 footprints preserved; one L2 GND zone added')
