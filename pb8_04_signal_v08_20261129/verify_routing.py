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
def move(f,x,y,delta):
 edits=[]
 for a,b,c in children(f):
  if tag(c)=='at':
   ox,oy,*ang=nums(c);oa=ang[0] if ang else 0
   edits.append((a,b,f'(at {x:g} {y:g} {oa+delta:g})'))
  elif delta and tag(c) in ('pad','property','fp_text'):
   for u,v,q in children(c):
    if tag(q)=='at':
     xx,yy,*an=nums(q);ang=an[0] if an else 0
     edits.append((a+u,a+v,f'(at {xx:g} {yy:g} {(ang+delta)%360:g})'))
 return edit(f,edits)
def transform(s,delta,addition):
 moves=delta['moves'];assert set(moves)=={'R309','R310','D301'}
 assert moves=={'R309':[55.5,68.625,0],'R310':[53.9,68.625,0],'D301':[57.5,65.5,-90]}
 expected={'R309':[58.5,65,-90],'R310':[56.5,64,-90],'D301':[55.5,67,180]}
 ids={'31f1d625-1173-47fa-9ccf-a7c66ed22976':'segment','ac9ff00a-d540-4706-98f5-4bffcf23cca6':'via'}
 edits=[];seen=set();removed=set()
 for a,b,c in children(s):
  k=tag(c)
  if k=='footprint' and ref(c) in moves:
   r=ref(c);assert nums(get(c,'at'))==expected[r];edits.append((a,b,move(c,*moves[r])));seen.add(r)
  elif k in ('segment','via'):
   for uid,kind in ids.items():
    if uid in c:
     assert k==kind and '(net "/GND")' in c;assert s[a-1]=='\t' and s[b]=='\n';edits.append((a-1,b+1,''));removed.add(uid)
 assert seen==set(moves) and removed==set(ids)
 new=edit(s,edits);assert new.endswith(')\n');return new[:-2]+addition+')\n'
if __name__=='__main__':
 a,b,p,d,x=map(Path,sys.argv[1:]);p=json.loads(p.read_text());d=json.loads(d.read_text());old=a.read_bytes();new=b.read_bytes();addition=x.read_text()
 assert hashlib.sha256(old).hexdigest()==p['baseline_pcb_sha256'] and hashlib.sha256(new).hexdigest()==p['candidate_pcb_sha256']
 assert transform(old.decode(),d,addition).encode()==new,'Unexpected PCB delta'
 for l in addition.splitlines():
  assert (l.lstrip().startswith('(segment ') and '(layer "F.Cu")' in l and any('(net "'+n+'")' in l for n in ['/USB_DM','/USB_DP','/J2_DM','/GND'])) or (l.lstrip().startswith('(via ') and '(net "/GND")' in l and '(layers "F.Cu" "B.Cu")' in l)
 assert sum(tag(c)=='segment' for _,_,c in children(addition.join(['(root\n',')'])))==10
 assert sum(tag(c)=='via' for _,_,c in children(addition.join(['(root\n',')'])))==1
 assert sum(tag(c)=='segment' for _,_,c in children(new.decode()))==242
 assert sum(tag(c)=='via' for _,_,c in children(new.decode()))==67
 print('USB placement/route delta PASS: R309/R310/D301 only; 1 GND segment and via removed, 10 segments and 1 via added; all other bytes unchanged')
