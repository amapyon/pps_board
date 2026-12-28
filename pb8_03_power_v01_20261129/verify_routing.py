"""Byte-preserving board diff and explicit route coordinate verification."""
import sys,re,hashlib,json,collections,math
from pathlib import Path
old,new,prov,plan=map(Path,sys.argv[1:]); p=json.loads(prov.read_text()); r=json.loads(plan.read_text()); a=old.read_bytes(); b=new.read_bytes()
assert hashlib.sha256(a).hexdigest()==p['baseline_pcb_sha256'];assert hashlib.sha256(b).hexdigest()==p['candidate_pcb_sha256']
s=b.decode(); orig=a.decode(); assert s.startswith(orig[:-2]) and s.endswith(')\n'); extra=s[len(orig)-2:-2].splitlines()
assert len(extra)==p['added_segments']+p['added_vias']
assert sum(x.lstrip().startswith('(segment ') for x in extra)==p['added_segments'];assert sum(x.lstrip().startswith('(via ') for x in extra)==p['added_vias']
for line,(net,l,w,a,c,label) in zip(extra,r['routes']):
 expected=f'(segment (start {a[0]:.6f} {a[1]:.6f}) (end {c[0]:.6f} {c[1]:.6f}) (width {w:.6f}) (layer "{l}.Cu") (net "{net}")'
 assert line.strip().startswith(expected) and math.dist(a,c)>0
for line,(net,a,d,h) in zip(extra[len(r['routes']):],r['vias']):
 expected=f'(via (at {a[0]:.6f} {a[1]:.6f}) (size {d:.6f}) (drill {h:.6f}) (layers "F.Cu" "B.Cu") (net "{net}")'
 assert line.strip().startswith(expected)
assert len({re.search(r'\(uuid "([^"]+)"\)',l)[1] for l in extra})==len(extra)
print(f"Routing-only diff PASS: {p['added_segments']} segments, {p['added_vias']} vias; all original board bytes preserved")
