"""Require raw zero violations; no reservation warnings allowed in PB5."""
import re,sys
from pathlib import Path
if len(sys.argv)!=2: raise SystemExit('Usage: verify_erc.py report.rpt')
s=Path(sys.argv[1]).read_text(encoding='utf-8-sig')
m=re.search(r'ERC messages:\s*(\d+)\s+Errors\s+(\d+)\s+Warnings\s+(\d+)',s)
if not m or any(int(v) for v in m.groups()) or re.search(r'^\[[^\]]+\]:',s,re.M): raise SystemExit('ERC FAIL: expected 0 errors / 0 warnings')
print('ERC PASS: 0 errors / 0 warnings')
