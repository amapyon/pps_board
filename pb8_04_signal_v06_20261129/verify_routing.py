import sys,hashlib,json,re
from pathlib import Path
old,new,prov,delta=map(Path,sys.argv[1:]);p=json.loads(prov.read_text());d=json.loads(delta.read_text());a=old.read_bytes();b=new.read_bytes()
assert hashlib.sha256(a).hexdigest()==p['baseline_pcb_sha256'] and hashlib.sha256(b).hexdigest()==p['candidate_pcb_sha256']
assert len(d['removed'])==2 and d['removed'][0].lstrip().startswith('(segment ') and d['removed'][1].lstrip().startswith('(via ')
assert d['replaced_before'].lstrip().startswith('(segment ') and d['replaced_after']==d['replaced_before'].replace('(start 59.762500 60.409330)','(start 61.410000 56.305000)') and d['replaced_after']!=d['replaced_before']
for s,t in [(s,'') for s in d['removed']]+[(d['replaced_before'],d['replaced_after'])]:
 assert '(net "/CC1_PC")' in s and a.count(s.encode())==1
 a=a.replace(s.encode(),t.encode(),1)
assert a==b,'Unexpected board change'
assert sum(l.lstrip().startswith(b'(segment') for l in b.splitlines())==239
assert sum(l.lstrip().startswith(b'(via') for l in b.splitlines())==65
print('Local repair diff PASS: one segment and one via removed; one In2.Cu CC1_PC segment rerouted; all other bytes unchanged')
