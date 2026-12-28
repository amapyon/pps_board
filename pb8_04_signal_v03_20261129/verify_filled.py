import sys,re,json,collections,decimal
from pathlib import Path
from hashlib import sha256
pat=re.compile(r'"(?:\\.|[^"\\])*"|[()]|[^\s()"]+')
def parse(s):
 stack=[];root=None
 for m in pat.finditer(s):
  t=m.group()
  if t=='(':
   a=[]
   if stack:stack[-1].append(a)
   else:root=a
   stack.append(a)
  elif t==')':stack.pop()
  else:
   if re.fullmatch(r'[-+]?\d+(?:\.\d+)?',t):t=str(decimal.Decimal(t).normalize())
   stack[-1].append(t)
 assert not stack and root[0]=='kicad_pcb';return root

def items(s,k):return [x for x in s if isinstance(x,list) and x[0]==k]
def one(s,k):return items(s,k)[0]
def canonical(x):
 # KiCad may reorder objects on save; compare nested geometry by UUID or normalized structure.
 if isinstance(x,list):return tuple(canonical(y) for y in x)
 return x

def records(s,k):return collections.Counter(canonical(x) for x in items(s,k))
a,b,out=map(Path,sys.argv[1:]);A=parse(a.read_text(encoding='utf-8-sig'));B=parse(b.read_text(encoding='utf-8-sig'))
# Use identity and exact coordinates/widths/nets for routes; allow serializer field ordering.
def selected(s,kind,keys):return collections.Counter(tuple((k,canonical(one(x,k))) for k in keys) for x in items(s,kind))
for kind,keys in [('segment',['start','end','width','layer','net','uuid']),('via',['at','size','drill','layers','net','uuid'])]:assert selected(A,kind,keys)==selected(B,kind,keys),kind+' changed after fill'
def padmap(s):
 d={}
 for f in items(s,'footprint'):
  ref=next(p[2] for p in items(f,'property') if p[1]=='"Reference"')
  d[ref]=(f[1],canonical(one(f,'at')),collections.Counter(tuple((k,canonical(one(p,k))) for k in ['at','size','layers']+(['net'] if items(p,'net') else [])+(['drill'] if items(p,'drill') else []))+(p[1],p[2],p[3]) for p in items(f,'pad')))
 return d
assert padmap(A)==padmap(B),'Footprint position or pad geometry/net changed after fill'
assert records(A,'gr_rect')==records(B,'gr_rect'),'Board outline changed after fill'
za=one(A,'zone');zb=one(B,'zone');assert len(items(B,'zone'))==1
for k in ['net','layer','uuid','polygon']:assert canonical(one(za,k))==canonical(one(zb,k)),k+' changed after fill'
filled=items(zb,'filled_polygon');assert filled,'No saved filled GND polygons'
res={'filled_polygon_count':len(filled),'segments':len(items(B,'segment')),'vias':len(items(B,'via')),'footprints':len(items(B,'footprint')),'filled_board_sha256':sha256(b.read_bytes()).hexdigest(),'fabrication':'HOLD'}
out.write_text(json.dumps(res,indent=2)+'\n',encoding='utf-8');print(json.dumps(res));print('Zone fill persisted; core geometry and pad mapping unchanged')
