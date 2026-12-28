"""Gate for partial routing, not fabrication approval."""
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
unexpected={k:v for k,v in counts.items() if k not in ('silk_edge_clearance','silk_overlap','silk_over_copper','unconnected_items')}
if blocked or errors or unexpected or not 0 < counts['unconnected_items'] < 168: raise SystemExit('Partial routing gate FAIL; inspect DRC, including new warnings or lack of connectivity improvement: '+str(unexpected))
print('Partial routing gate PASS (not fully routed). Fabrication/power-up HOLD.')
