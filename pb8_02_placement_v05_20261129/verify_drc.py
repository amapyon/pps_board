"""Gate for an unrouted, provisional placement, not fabrication approval."""
import collections, json, re, sys
from pathlib import Path
p=Path(sys.argv[1]); out=Path(sys.argv[2]); s=p.read_text(encoding='utf-8-sig')
if '** End of Report **' not in s: raise SystemExit('Incomplete DRC report')
rows=re.findall(r'^\[([^\]]+)\]:[^\n]*\n([^\n]*)',s,re.M)
counts=collections.Counter(k for k,v in rows)
errors=collections.Counter(k for k,v in rows if re.search(r'\berror\b',v,re.I) and k!='unconnected_items')
# Fail closed on unrecognized severity or missing report structure.
unknown=[(k,v) for k,v in rows if not re.search(r'\b(error|warning|exclusion|ignore|excluded)\b',v,re.I)]
if not rows or unknown: raise SystemExit('Unexpected DRC format/severity: '+str(unknown[:3]))
blocked={k:counts[k] for k in ('copper_edge_clearance','hole_clearance','lib_footprint_mismatch','lib_footprint_issues') if counts[k]}
res={'counts':dict(counts),'non_routing_errors':dict(errors),'target_violations':blocked,'unconnected_items':counts['unconnected_items'],'fabrication':'HOLD','library_mismatch_expected':False}
out.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8')
print(json.dumps(res,ensure_ascii=True))
if blocked or errors: raise SystemExit('Placement and library gate FAIL; inspect DRC')
print('Placement and library gate PASS (unrouted; remaining warnings require review). Fabrication/power-up HOLD.')
