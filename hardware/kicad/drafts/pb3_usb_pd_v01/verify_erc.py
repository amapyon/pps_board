"""Accept only explicitly listed stage-reservation warnings; no ERC exclusions added."""
import re, sys
from pathlib import Path
from collections import Counter
if len(sys.argv)!=2: raise SystemExit('Usage: verify_erc.py report.rpt')
s=Path(sys.argv[1]).read_text(encoding='utf-8-sig')
expected=Counter((Path(__file__).resolve().parent/'expected_erc_labels.txt').read_text().splitlines())
summary=re.search(r'ERC messages:\s*(\d+)\s+Errors\s+(\d+)\s+Warnings\s+(\d+)',s)
if not summary: raise SystemExit('ERC summary missing')
total,errors,warnings=map(int,summary.groups())
# Split by violation heading, checking severity and exactly one quoted label in detail.
headers=list(re.finditer(r'^\[([^\]]+)\]:.*$',s,re.M))
actual=Counter()
for i,h in enumerate(headers):
    b=s[h.end():headers[i+1].start() if i+1<len(headers) else summary.start()]
    m=re.findall(r"Label '([^']+)'",b)
    if h[1]!='isolated_pin_label' or not re.search(r';\s*warning\b',b) or len(m)!=1:
        raise SystemExit('Unexpected ERC violation: '+h[0])
    actual.update(m)
if errors or warnings!=len(headers) or total!=warnings or actual!=expected:
    raise SystemExit(f'ERC REVIEW FAIL: errors={errors}, warnings={warnings}, missing={expected-actual}, extra={actual-expected}')
print(f'ERC STAGE ACCEPTED: {warnings} expected reservation warnings, 0 errors, 0 unexpected warnings (raw ERC is not PASS)')
