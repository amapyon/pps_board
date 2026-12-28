import re,json,sys,hashlib
from pathlib import Path
pat=re.compile(r'"(?:\\.|[^"\\])*"|[()]|[^\s()"]+')
def children(s):
 dep=0;out=[]
 for m in pat.finditer(s):
  t=m.group()
  if t=='(':
   dep+=1
   if dep==2:start=m.start()
  elif t==')':
   if dep==2:out.append((start,m.end(),s[start:m.end()]))
   dep-=1
 assert dep==0;return out
def tag(s):return re.match(r'\(([^\s()]+)',s)[1]
def get(s,k):return next(c for _,_,c in children(s) if tag(c)==k)
def ref(s):return re.search(r'\(property "Reference" "([^"]+)"',s)[1]
def nums(s):return [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?',s)]
def edit(s,edits):
 for a,b,t in sorted(edits,reverse=True):s=s[:a]+t+s[b:]
 return s
def transform(s,delta,addition):
 ids=['5986ee88-db66-4b69-b430-3e6109f361be', '425cdced-02e5-415c-b9f2-c0848185a47d', 'f4ce24bd-1fc4-434d-9068-7cc48e08f3ec']
 assert set(delta['removed_uuids'])==set(ids)
 edits=[];seen=set()
 for a,b,c in children(s):
  if tag(c)!='segment':continue
  for uid in ids:
   if uid in c:
    assert '(net "/3V3")' in c and '(layer "B.Cu")' in c and nums(get(c,'width'))==[.5]
    assert s[a-1]=='\t' and s[b]=='\n';edits.append((a-1,b+1,''));seen.add(uid)
 assert seen==set(ids)
 new=edit(s,edits);assert new.endswith(')\n');return new[:-2]+addition+')\n'
if __name__=='__main__':
 a,b,p,d,x=map(Path,sys.argv[1:]);p=json.loads(p.read_text());d=json.loads(d.read_text());old=a.read_bytes();new=b.read_bytes();addition=x.read_text()
 assert hashlib.sha256(old).hexdigest()==p['baseline_pcb_sha256'] and hashlib.sha256(new).hexdigest()==p['candidate_pcb_sha256']
 assert transform(old.decode(),d,addition).encode()==new,'Unexpected PCB delta'
 seg=[]
 for _,_,c in children('(root\n'+addition+')'):
  assert tag(c)=='segment' and get(c,'net')=='(net "/3V3")' and get(c,'layer')=='(layer "B.Cu")' and nums(get(c,'width'))==[.5]
  seg.append((tuple(nums(get(c,'start'))),tuple(nums(get(c,'end')))))
 assert seg==[((51.27, 60.16), (52, 61.55)), ((52, 61.55), (55.7, 63.6)), ((55.7, 63.6), (61.35933, 62.525))]
 assert sum(tag(c)=='segment' for _,_,c in children(new.decode()))==256
 assert sum(tag(c)=='via' for _,_,c in children(new.decode()))==71
 print('GND continuity repair delta PASS: three 0.50 mm B.Cu 3V3 segments replaced; no vias or other bytes changed')
