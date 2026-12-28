"""Check KiCad XML against reviewed pin table, including isolated NC pin."""
import csv, sys, xml.etree.ElementTree as ET
from pathlib import Path
if len(sys.argv) != 2:
    raise SystemExit('Usage: python verify_netlist.py netlist.xml')
with (Path(__file__).resolve().parent / 'PB1_PB2_PB3_PB4_PB5_PIN_NETS.csv').open(encoding='utf-8-sig', newline='') as f:
    rows = list(csv.DictReader(f))
expected = {(r['Ref'], r['Pin']): r['Net'] for r in rows}
if len(expected) != 246 or len(rows) != 246:
    raise SystemExit('Invalid expected pin table')
root = ET.parse(sys.argv[1]).getroot()
if root.tag != 'export' or root.find('nets') is None:
    raise SystemExit('Not a KiCad XML netlist')
actual, groups = {}, {}
for net in root.findall('./nets/net'):
    name = net.attrib['name'].lstrip('/')
    nodes = [(n.attrib['ref'], n.attrib['pin']) for n in net.findall('node')]
    for key in nodes:
        if key[0].startswith('#'):
            continue
        if key in actual:
            raise SystemExit(f'Duplicate pin: {key}')
        actual[key] = name
        groups[key] = nodes
bad = []
for key, name in expected.items():
    if name == 'NC':
        # KiCad versions may omit explicit NC pads or assign a singleton unconnected net.
        if key in actual and not (actual[key].lower().startswith('unconnected-') and groups[key] == [key]):
            bad.append(f'{key}: expected isolated NC, found {actual[key]} {groups[key]}')
    elif actual.get(key) != name:
        bad.append(f'{key}: expected {name}, actual {actual.get(key, "MISSING")}')
for key in sorted(actual.keys() - expected.keys()):
    bad.append(f'Unexpected pin {key}: {actual[key]}')
if bad:
    print('\n'.join(bad))
    raise SystemExit(f'NETLIST FAIL: {len(bad)} differences')
print('NETLIST PASS: 237 named physical pins (0 MCU signal reservations) + 9 isolated NC (NC absence permitted)')
