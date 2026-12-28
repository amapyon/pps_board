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
# Per-net open count, using both item descriptions; reject missing net identity on any open.
parts=re.split(r'^\[([^\]]+)\]:',s,flags=re.M);power={'/GND','/3V3','/REG_IN','/PC_VBUS','/PD_VBUS'};required_analog={'/INA_IN_P','/INA_IN_N','/ADC_J1_VBUS','/SHUNT_SEL_P','/I_IN','/I_OUT','/EXT_SHUNT_P'};required_signal={'/PD_CC1','/CC1_PC_RD','/PD_CC2','/CC1_PD','/CC2_PD','/CC1_PC','/CC2_PC','/CC2_PC_RD','/USB_DM','/J2_DM'};signal_opens=collections.Counter();analog_opens=collections.Counter();opens=collections.Counter();unknown_open=[];partial_opens=collections.Counter()
for k,body in zip(parts[1::2],parts[2::2]):
 if k!='unconnected_items':continue
 nets=set(re.findall(r'\[(/[^\]\r\n]+)\]',body))
 if not nets:unknown_open.append(body[:200])
 for net in nets & {'/USB_DP','/J2_DM','/J2_DP'}:partial_opens[net]+=1
 for net in nets & power:opens[net]+=1
 for net in nets & required_analog:analog_opens[net]+=1
 for net in nets & required_signal:signal_opens[net]+=1
res['partial_usb_unconnected']=dict(partial_opens);res['power_net_unconnected']=dict(opens);res['required_analog_unconnected']=dict(analog_opens);res['required_signal_unconnected']=dict(signal_opens);res['unclassified_open_items']=len(unknown_open)
out.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8')
print(json.dumps(res,ensure_ascii=True))
unexpected={k:v for k,v in counts.items() if k not in ('silk_edge_clearance','silk_overlap','silk_over_copper','unconnected_items')}
if any(partial_opens[k]>v for k,v in {'/USB_DP':2,'/J2_DM':0,'/J2_DP':1}.items()) or blocked or errors or unexpected or opens or analog_opens or signal_opens or unknown_open or not 0 <= counts['unconnected_items'] <= 61: raise SystemExit('Partial routing gate FAIL; inspect DRC, including new warnings or regression from v08: '+str(unexpected))
print('USB connector-side routing gate PASS (other signals not fully routed). Fabrication/power-up HOLD.')
