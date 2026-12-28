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
 ids={'0293bc78-003f-44dd-9de9-1be9fd720bca':('/PC_VBUS','B.Cu',1.5),'3329b056-51a2-4279-8490-518254e42276':('/3V3','In2.Cu',0.5),'fb1e893f-84d9-4f67-9ba7-5514f46cbd7d':('/3V3','In2.Cu',0.5)}
 assert set(delta['removed_uuids'])==set(ids)
 edits=[];seen=set()
 for a,b,c in children(s):
  if tag(c)!='segment':continue
  for uid,(n,l,w) in ids.items():
   if uid in c:
    assert '(net "'+n+'")' in c and '(layer "'+l+'")' in c and nums(get(c,'width'))==[w]
    assert s[a-1]=='\t' and s[b]=='\n';edits.append((a-1,b+1,''));seen.add(uid)
 assert seen==set(ids)
 new=edit(s,edits);assert new.endswith(')\n');return new[:-2]+addition+')\n'
if __name__=='__main__':
 a,b,p,d,x=map(Path,sys.argv[1:]);p=json.loads(p.read_text());d=json.loads(d.read_text());old=a.read_bytes();new=b.read_bytes();addition=x.read_text()
 assert hashlib.sha256(old).hexdigest()==p['baseline_pcb_sha256'] and hashlib.sha256(new).hexdigest()==p['candidate_pcb_sha256']
 assert transform(old.decode(),d,addition).encode()==new,'Unexpected PCB delta'
 from collections import Counter
 seg=Counter();vias=Counter()
 for _,_,c in children('(root\n'+addition+')'):
  n=get(c,'net')[5:-1].strip('"');k=tag(c)
  if k=='segment':
   l=get(c,'layer')[7:-1].strip('"');w=nums(get(c,'width'))[0]
   assert (n,l,w) in {('/J2_DP','F.Cu',.2),('/J2_DM','F.Cu',.2),('/J2_DP','In2.Cu',.2),('/J2_DM','In2.Cu',.2),('/PC_VBUS','B.Cu',1.5),('/3V3','B.Cu',.5)}
   seg[n,l]+=1
  elif k=='via':
   assert n in ('/J2_DP','/J2_DM') and nums(get(c,'size'))==[.6] and nums(get(c,'drill'))==[.3] and get(c,'layers')=='(layers "F.Cu" "B.Cu")'
   vias[n]+=1
  else:raise AssertionError(k)
 assert seg=={('/J2_DP','F.Cu'):2,('/J2_DM','F.Cu'):2,('/J2_DP','In2.Cu'):4,('/J2_DM','In2.Cu'):3,('/PC_VBUS','B.Cu'):3,('/3V3','B.Cu'):3}
 assert vias=={'/J2_DP':2,'/J2_DM':2}
 assert sum(tag(c)=='segment' for _,_,c in children(new.decode()))==256
 assert sum(tag(c)=='via' for _,_,c in children(new.decode()))==71
 print('USB connector routing delta PASS: 3 power segments removed, 17 segments and 4 vias added; footprints and all other bytes unchanged')
