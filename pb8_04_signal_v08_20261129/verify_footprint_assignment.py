"""Validate all 53 exported component footprint assignments against the reviewed BOM."""
import csv, sys, xml.etree.ElementTree as ET
from pathlib import Path
root = ET.parse(sys.argv[1]).getroot()
with Path(sys.argv[2]).open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))
expected = {r['Ref']:r['Footprint_candidate'] for r in rows}
comps = root.findall('./components/comp')
actual = {c.attrib['ref']:c.findtext('footprint', default='') for c in comps}
if len(rows) != 53 or len(expected) != 53 or len(comps) != 53 or actual != expected:
    raise SystemExit('Footprint assignment FAIL: '+str([(r,expected.get(r),actual.get(r)) for r in sorted(expected.keys() | actual.keys()) if expected.get(r)!=actual.get(r)]))
print('Footprint assignment PASS: 53 components including local USB footprint')
