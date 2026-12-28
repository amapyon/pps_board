import sys,hashlib,json
from pathlib import Path
old,new,prov,delta,addition=map(Path,sys.argv[1:]);p=json.loads(prov.read_text());d=json.loads(delta.read_text());a=old.read_bytes();b=new.read_bytes();x=addition.read_bytes()
assert hashlib.sha256(a).hexdigest()==p['baseline_pcb_sha256'] and hashlib.sha256(b).hexdigest()==p['candidate_pcb_sha256']
assert len(d['removed'])==p['removed_segments']==14
for line in d['removed']:
 s=line.encode();assert s.lstrip().startswith(b'(segment ') and b'(net "/3V3")' in s and b'(layer "F.Cu")' in s and a.count(s)==1;a=a.replace(s,b'',1)
assert a.endswith(b')\n') and b==a[:-2]+x+b')\n', 'Unexpected board change'
for l in x.splitlines():
 assert (l.lstrip().startswith(b'(segment ') and (b'(net "/3V3")' in l or b'(net "/CC2_PC_RD")' in l) and (b'(layer "F.Cu")' in l or b'(layer "In2.Cu")' in l)) or (l.lstrip().startswith(b'(via ') and b'(net "/3V3")' in l and b'(layers "F.Cu" "B.Cu")' in l)
assert sum(l.lstrip().startswith(b'(segment ') for l in x.splitlines())==p['added_segments']==8
assert sum(l.lstrip().startswith(b'(via ') for l in x.splitlines())==p['added_vias']==2
assert sum(l.lstrip().startswith(b'(segment') for l in b.splitlines())==p['segments']==233
assert sum(l.lstrip().startswith(b'(via') for l in b.splitlines())==p['vias']==67
print('Local 3V3 relocation and CC2_RD diff PASS: 14 segments removed, 8 segments and 2 vias added; other bytes unchanged')
