"""PB8-02: local KiCad 10 footprint placement trial. No routing/fabrication."""
import csv, hashlib, json, math, re, sys, zipfile, shutil
from pathlib import Path
from collections import defaultdict

SOURCE_HASH='bb24a4504e9f0033c644cdbdf9aa9d92bb99898da4b53b1843a32308574f48ac'
DRAFT='hardware/kicad/drafts/pb6_usb5_v09/'
STEM='pb6_usb5_review_v09'
BOM='PB1_PB2_PB3_PB4_PB5_BOM_DRAFT.csv'
PINS='PB1_PB2_PB3_PB4_PB5_PIN_NETS.csv'
WIDTH=20.32
ROW=17.78
PIN1_Y=7.62
LENGTHS=[round(76.2+2.54*i,2) for i in range(21)]
GAP=0.25
EDGE=0.25
# Placement targets in mm from upper end; lower PD support follows the actual J1.
GROUPS=[
 (['R401'],(5.0,-9)),
 (['U101'],(10.16,24)),
 (['U201'],(14.3,13)),
 (['U401'],(10.16,-16)),
 (['SW201','SW301','J301','J402','J403','JP401'],(10.16,39)),
 (['C205','C204','R411','R412','C403'],(10.16,24)),
 (['R309','R310','D301','D302','F307','F308','R303','R304','D305','D306','R311','R312'],(10.16,12)),
 (['F201','C201','C202','R201','D203'],(14.3,13)),
 (['R402','R403','R404','R405','R406','R407','C402','C401','R408','R409','R410'],(10.16,-16)),
 (['R301','R302','R305','R306','D303','D304'],(10.16,-8)),
]
# A missing logical terminal may only be represented by its specified physically common partner.
USB_PAIRS=[('A1','B12'),('A4','B9'),('A9','B4'),('A12','B1')]

def require(cond,msg):
    if not cond: raise RuntimeError(msg)
def sha(data): return hashlib.sha256(data).hexdigest()
def overlap(a,b,gap=GAP):
    return not (a[2]+gap <= b[0]+1e-6 or b[2]+gap <= a[0]+1e-6 or a[3]+gap <= b[1]+1e-6 or b[3]+gap <= a[1]+1e-6)
def shift(b,x,y): return (b[0]+x,b[1]+y,b[2]+x,b[3]+y)
def inside(b,l,edge=EDGE): return b[0]>=edge-1e-6 and b[1]>=edge-1e-6 and b[2]<=WIDTH-edge+1e-6 and b[3]<=l-edge+1e-6

def load_source(zip_path,out):
    require(sha(zip_path.read_bytes())==SOURCE_HASH,'v09 archive SHA-256 mismatch')
    with zipfile.ZipFile(zip_path) as z:
        m=json.loads(z.read('manifest.json'))
        for ent in m['files']:
            data=z.read(ent['path']); require(sha(data)==ent['sha256'],'source manifest mismatch: '+ent['path'])
        require(set(z.namelist())=={'manifest.json'}|{e['path'] for e in m['files']},'unexpected archive entries')
        for name in z.namelist():
            if name.startswith(DRAFT):
                rel=Path(name[len(DRAFT):]); require(not rel.is_absolute() and '..' not in rel.parts,'unsafe member')
                path=out/rel; path.parent.mkdir(parents=True,exist_ok=True); path.write_bytes(z.read(name))
    with (out/BOM).open(encoding='utf-8-sig',newline='') as f: bom=list(csv.DictReader(f))
    with (out/PINS).open(encoding='utf-8-sig',newline='') as f: pins=list(csv.DictReader(f))
    require(len(bom)==53 and len({r['Ref'] for r in bom})==53 and sum(r['Mount']=='DNP' for r in bom)==16 and sum(r['Mount']=='FIT candidate' for r in bom)==37 and len({r['Footprint_candidate'] for r in bom})==17,'BOM counts')
    require(len(pins)==246 and len({(r['Ref'],r['Pin']) for r in pins})==246,'pin table counts')
    require({r['Ref'] for r in pins}=={r['Ref'] for r in bom},'BOM/pin refs')
    require(not ({'J401','J503'} & {r['Ref'] for r in bom}),'obsolete terminals')
    pinmap={(r['Ref'],r['Pin']):r['Net'] for r in pins}
    for ref in ('J501','J502'):
        require({n for r,n in pinmap if r==ref}=={str(i) for i in range(1,26)},ref+' must have 25 pins')
    for key,val in {('J501','24'):'I_IN',('J501','25'):'I_OUT',('J502','1'):'GND',('J502','2'):'PC_VBUS',('J502','23'):'3V3',('J502','24'):'GND',('J502','25'):'PD_VBUS'}.items():
        require(pinmap[key]==val,'v09 power pin mismatch '+str(key))
    grouped=[r for rs,_ in GROUPS for r in rs]+['J1','J2','J501','J502']
    require(len(grouped)==len(set(grouped)) and set(grouped)=={r['Ref'] for r in bom},'placement group coverage')
    text=(out/(STEM+'.kicad_sch')).read_text(encoding='utf-8')
    root=re.search(r'^\(kicad_sch.*?\(uuid ([0-9a-f-]{36})\)',text).group(1)
    ids={}
    for line in text.splitlines():
        if line.startswith('(symbol (lib_id '):
            ref=re.search(r'\(property "Reference" "([^"]+)"',line).group(1)
            if ref.startswith('#'): continue
            uid=re.search(r'\(uuid ([0-9a-f-]{36})\)',line).group(1)
            fp=re.search(r'\(property "Footprint" "([^"]+)"',line).group(1)
            ids[ref]=(uid,fp,'(dnp yes)' in line)
    require(set(ids)=={r['Ref'] for r in bom},'schematic reference set mismatch')
    for r in bom:
        require(ids[r['Ref']][1]==r['Footprint_candidate'] and ids[r['Ref']][2]==(r['Mount']=='DNP'),'schematic BOM mismatch '+r['Ref'])
    return bom,pins,root,ids

def pad_assignment(ref,actual,expected):
    """Match exact pads; permit only explicit same-net USB shared pad pairs."""
    covered=set(); result={}
    for name in actual:
        if not name: continue
        if name in expected: names=[name]
        elif ref in ('J1','J2') and ('/' in name or ',' in name):
            names=re.split(r'[/,]',name)
            require(len(names)==2 and any(set(names)==set(pair) for pair in USB_PAIRS),f'{ref}: unexpected combined pad {name}')
        else: raise RuntimeError(f'{ref}: unexpected pad {name}')
        vals={expected[n] for n in names}
        require(len(vals)==1,f'{ref}: conflicting shared pad {name}')
        covered.update(names); result[name]=vals.pop()
    if ref in ('J1','J2'):
        for a,b in USB_PAIRS:
            require(expected[a]==expected[b],f'{ref}: pair mismatch {a}/{b}')
            if a in covered or b in covered: covered.update((a,b))
    require(covered==set(expected),f'{ref}: missing logical pads {set(expected)-covered}')
    return result

def bbox_tuple(box,pc): return tuple(pc.ToMM(n) for n in (box.GetX(),box.GetY(),box.GetRight(),box.GetBottom()))
def union(bs): return (min(x[0] for x in bs),min(x[1] for x in bs),max(x[2] for x in bs),max(x[3] for x in bs))
def point(pc,x,y): return pc.VECTOR2I(pc.FromMM(x),pc.FromMM(y))

def geometry(fp,pc,angle):
    fp.SetOrientationDegrees(angle); fp.SetPosition(point(pc,0,0))
    pads=[bbox_tuple(p.GetBoundingBox(),pc) for p in fp.Pads()]
    cy=[bbox_tuple(g.GetBoundingBox(),pc) for g in fp.GraphicalItems() if g.GetLayer()==pc.F_CrtYd]
    require(bool(cy),fp.GetReference()+': no F.CrtYd geometry')
    return union(cy+pads),union(pads)

def usb_edge(fp,pc):
    # Library's PCB-edge marker (Dwgs.User horizontal line). Fail on ambiguous geometry.
    fp.SetOrientationDegrees(0); fp.SetPosition(point(pc,0,0))
    ys=[]
    for g in fp.GraphicalItems():
        if g.GetLayer()!=pc.Dwgs_User or not hasattr(g,'GetStart') or not hasattr(g,'GetEnd'): continue
        a,b=g.GetStart(),g.GetEnd()
        if abs(pc.ToMM(a.y-b.y))<0.001 and abs(pc.ToMM(a.x-b.x))>5:
            ys.append(round(pc.ToMM(a.y),5))
    require(len(set(ys))==1,f'USB board-edge marker ambiguous: {ys}')
    require(ys[0]>0,f'USB orientation unexpected: {ys[0]}')
    return ys[0]

def place_trial(geo,edges,length):
    placed={}; occ=[]
    def accept(ref,x,y,angle,kind='normal'):
        b,p=geo[ref,angle]; b=shift(b,x,y); p=shift(p,x,y)
        if not inside(p,length): return False
        if kind=='normal' and not inside(b,length,0): return False
        if kind=='header' and (b[1]<0 or b[3]>length): return False
        if kind=='usb' and (b[0]<0 or b[2]>WIDTH): return False
        if any(overlap(b,z) for z in occ): return False
        placed[ref]=(x,y,angle,b,p); occ.append(b); return True
    for r,x in [('J501',(WIDTH-ROW)/2),('J502',(WIDTH+ROW)/2)]:
        if not accept(r,x,PIN1_Y,0,'header'): return None,'header geometry'
    if not accept('J2',WIDTH/2,edges['J2'],180,'usb'): return None,'J2 edge/clearance'
    if not accept('J1',WIDTH/2,length-edges['J1'],0,'usb'): return None,'J1 edge/clearance'
    # Greedy grid candidates, prioritizing function-group target and larger parts first.
    for refs,(tx,ty) in GROUPS:
        ty=length+ty if ty<0 else ty
        for r in sorted(refs,key=lambda r:(0 if r=='R401' else 1 if r=='U401' else 2,-(geo[r,0][0][2]-geo[r,0][0][0])*(geo[r,0][0][3]-geo[r,0][0][1]))):
            # Keep shunt/measurement together near J501 pins 24/25.
            if r=='R401': gx,gy=5.0,PIN1_Y+23.5*2.54
            elif r=='U401' and 'R401' in placed: gx,gy=WIDTH/2,placed['R401'][1]-6
            elif r in ('C205','C204','R411','R412','C403'):
                gx,gy=placed['U101'][0],placed['U101'][1]+5
            elif r in ('R402','R403','R404','R405','R406','R407','C402','C401','R408','R409','R410'):
                gx,gy=placed['U401'][0],placed['U401'][1]
            elif r in ('F201','C201','C202','R201','D203'):
                gx,gy=placed['U201'][0],placed['U201'][1]
            else: gx,gy=tx,ty
            best=None
            for ang in (0,90,180,270):
                b,p=geo[r,ang]
                # Score centers; anchor may be at pin 1 rather than body center.
                cx=(b[0]+b[2])/2; cy=(b[1]+b[3])/2
                for ix in range(1,math.floor(WIDTH/.5)+1):
                    x=ix*.5-cx
                    for iy in range(1,math.floor(length/.5)+1):
                        y=iy*.5-cy
                        score=(ix*.5-gx)**2+(iy*.5-gy)**2+ang*.0001
                        if best is not None and score>=best[0]: continue
                        bb,pp=shift(b,x,y),shift(p,x,y)
                        if not inside(bb,length,0) or not inside(pp,length): continue
                        if any(overlap(bb,z) for z in occ): continue
                        best=(score,x,y,ang)
            if best is None: return None,'no room for '+r
            require(accept(r,*best[1:]),'placement internal error '+r)
    require(set(placed)=={r for r,a in geo},'placement ref coverage')
    return placed,'placement geometry candidate'

def run(zip_path,foot_root,out,log):
    import pcbnew as pc
    bom,pins,root,ids=load_source(zip_path,out)
    print('Source SHA-256 and manifest PASS; schematic/BOM/pin table counts PASS',flush=True)
    refs={r['Ref']:r for r in bom}; expected=defaultdict(dict)
    for r in pins: expected[r['Ref']][r['Pin']]=r['Net']
    board=pc.BOARD(); board.SetCopperLayerCount(2)
    nets={}
    for name in sorted({r['Net'] for r in pins}-{'NC'}):
        n=pc.NETINFO_ITEM(board,'/'+name); board.Add(n); nets[name]=n
    fps={}; geo={}; edges={}; librows=[]; padrows=[]
    for ref,r in refs.items():
        lib,name=r['Footprint_candidate'].split(':',1)
        libdir=(out if lib=='PPSBoard' else foot_root)/(lib+'.pretty')
        fpath=libdir/(name+'.kicad_mod'); require(fpath.is_file(),f'missing footprint {fpath}')
        fp=pc.FootprintLoad(str(libdir),name); require(fp is not None,'cannot load '+ref)
        require(fp.GetLayer()==pc.F_Cu,'non-front footprint '+ref)
        fp.SetReference(ref); fp.SetValue(r['Value']); fp.SetFPIDAsString(r['Footprint_candidate']); fp.SetDNP(r['Mount']=='DNP')
        fp.Value().SetVisible(False)
        # Root-sheet UUID and symbol UUID from the exact source. No guessed relinking.
        link='/'+root+'/'+ids[ref][0]
        try:
            path=pc.KIID_PATH(link)
        except TypeError:
            path=pc.KIID_PATH()
            for ident in (root,ids[ref][0]):
                if hasattr(path,'push_back'): path.push_back(pc.KIID(ident))
                elif hasattr(path,'append'): path.append(pc.KIID(ident))
                else: raise RuntimeError('KiCad KIID_PATH constructor/append API unsupported')
        require(path.AsString().strip('/')==link.strip('/'),'UUID path mismatch '+ref)
        fp.SetPath(path)
        board.Add(fp); fps[ref]=fp
        mapping=pad_assignment(ref,[p.GetNumber() for p in fp.Pads()],expected[ref])
        for p in fp.Pads():
            num=p.GetNumber()
            if not num:
                require(p.GetAttribute()==pc.PAD_ATTRIB_NPTH,'unnumbered non-NPTH pad '+ref); continue
            net=mapping[num]
            if net!='NC': p.SetNet(nets[net]); require(p.GetNetname()=='/'+net,'net assignment mismatch '+ref+'/'+num)
            else: require(not p.GetNetname(),'NC unexpectedly connected '+ref+'/'+num)
            padrows.append([ref,num,net])
        for ang in (0,90,180,270): geo[ref,ang]=geometry(fp,pc,ang)
        if ref in ('J1','J2'): edges[ref]=usb_edge(fp,pc)
        if ref in ('J501','J502'):
            fp.SetOrientationDegrees(0); fp.SetPosition(point(pc,0,0))
            pp={p.GetNumber():p.GetPosition() for p in fp.Pads()}
            for i in range(1,26):
                q=pp[str(i)]
                require(abs(pc.ToMM(q.x))<0.001 and abs(pc.ToMM(q.y)-(i-1)*2.54)<0.001,ref+' unexpected header pin geometry')
        librows.append([ref,r['Footprint_candidate'],str(fpath),sha(fpath.read_bytes())])
    require(len(fps)==53,'footprint count')
    write_csv(log/'footprint_sources.csv',['Ref','Footprint','Path','SHA256'],librows)
    write_csv(log/'physical_pad_nets.csv',['Ref','Pad','Net'],padrows)
    print('53 footprints loaded; 246 logical pin mappings checked',flush=True)
    trials=[]; placed=None
    for length in LENGTHS:
        placed,reason=place_trial(geo,edges,length); trials.append([length,reason]); print(f'{WIDTH} x {length}: {reason}',flush=True)
        if placed: break
    write_csv(log/'placement_trials.csv',['Length_mm','Result'],trials)
    require(placed is not None,'no layout candidate within trial range; no PCB written')
    offset=(50,50)
    for ref,(x,y,angle,b,p) in placed.items():
        f=fps[ref]; f.SetOrientationDegrees(angle); f.SetPosition(point(pc,x+offset[0],y+offset[1])); f.SetIsPlaced(True)
    for (x1,y1),(x2,y2) in zip([(0,0),(WIDTH,0),(WIDTH,length),(0,length)],[(WIDTH,0),(WIDTH,length),(0,length),(0,0)]):
        line=pc.PCB_SHAPE(); line.SetShape(pc.SHAPE_T_SEGMENT); line.SetLayer(pc.Edge_Cuts); line.SetWidth(pc.FromMM(.05)); line.SetStart(point(pc,x1+50,y1+50)); line.SetEnd(point(pc,x2+50,y2+50)); board.Add(line)
    board.BuildConnectivity()
    path=out/(STEM+'.kicad_pcb'); require(not path.exists(),'PCB already exists')
    pc.SaveBoard(str(path),board)
    require(path.is_file() and path.stat().st_size>0,'PCB save failed')
    reloaded=pc.LoadBoard(str(path)); require(len(list(reloaded.GetFootprints()))==53,'reload count mismatch')
    require({f.GetReference() for f in reloaded.GetFootprints()}==set(refs),'reload reference coverage')
    for fp in reloaded.GetFootprints():
        ref=fp.GetReference(); require(ref in refs,'unexpected ref after reload')
        require(fp.GetPath().AsString().strip('/')==('/'+root+'/'+ids[ref][0]).strip('/'),'reload UUID mismatch '+ref)
        require(fp.IsDNP()==(refs[ref]['Mount']=='DNP'),'reload DNP mismatch '+ref)
        x,y,angle,_,_=placed[ref]
        q=fp.GetPosition()
        require(abs(pc.ToMM(q.x)-x-offset[0])<.001 and abs(pc.ToMM(q.y)-y-offset[1])<.001,'reload position mismatch '+ref)
        mapping=pad_assignment(ref,[p.GetNumber() for p in fp.Pads()],expected[ref])
        for p in fp.Pads():
            if not p.GetNumber(): continue
            val=mapping[p.GetNumber()]
            require(p.GetNetname()==('' if val=='NC' else '/'+val),'reload net mismatch '+ref)
    write_csv(log/'placement.csv',['Ref','X_from_left_mm','Y_from_top_mm','Rotation_deg','Courtyard_left','Courtyard_top','Courtyard_right','Courtyard_bottom','Mount'],[[r,round(x,4),round(y,4),a,*[round(v,4) for v in b],refs[r]['Mount']] for r,(x,y,a,b,p) in sorted(placed.items())])
    write_svg(log/'placement.svg',placed,refs,length)
    # Actual placed pad center distances, not routed length. Preserve review evidence.
    # Select nearest matching pads by net, not assumed pin numbering on passives.
    pairs=[('J2','R310','J2_DP'),('J2','R309','J2_DM'),('J502','F201','PC_VBUS'),('J501','R401','I_IN'),('J501','R401','I_OUT'),('J1','J502','PD_VBUS'),('U101','C205','3V3'),('U401','R406','INA_IN_P'),('U401','R407','INA_IN_N'),('R309','U101','USB_DM'),('R310','U101','USB_DP'),('R305','U101','PD_CC1'),('R306','U101','PD_CC2')]
    distances=[]
    for a,b,n in pairs:
        aa=[p for p in fps[a].Pads() if p.GetNetname()=='/'+n]; bb=[p for p in fps[b].Pads() if p.GetNetname()=='/'+n]
        require(aa and bb,'distance net mismatch '+a+'/'+b+'/'+n)
        dist,i,j=min((math.hypot(pc.ToMM(i.GetPosition().x-j.GetPosition().x),pc.ToMM(i.GetPosition().y-j.GetPosition().y)),i.GetNumber(),j.GetNumber()) for i in aa for j in bb)
        distances.append([a,i,b,j,n,round(dist,3)])
    write_csv(log/'critical_pad_distances.csv',['Ref_A','Pad_A','Ref_B','Pad_B','Net','Straight_line_mm'],distances)
    print(f'PCB placement candidate: {path}; size {WIDTH} x {length}; NOT ROUTED. Fabrication/power-up HOLD.',flush=True)

def write_csv(path,head,rows):
    with path.open('x',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(head); w.writerows(rows)

def write_svg(path,placed,refs,length):
    from html import escape
    scale=12; margin=25; w=WIDTH*scale+2*margin; h=length*scale+2*margin
    a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',f'<rect width="{w}" height="{h}" fill="white"/>',f'<rect x="{margin}" y="{margin}" width="{WIDTH*scale}" height="{length*scale}" fill="#edf5ed" stroke="#375a46"/>']
    for ref,(x,y,ang,b,p) in placed.items():
        l,t,r,bt=b; fill='#dde0e4' if refs[ref]['Mount']=='DNP' else '#aac7b6'
        a.append(f'<rect x="{margin+l*scale:.3f}" y="{margin+t*scale:.3f}" width="{(r-l)*scale:.3f}" height="{(bt-t)*scale:.3f}" fill="{fill}" stroke="#444" stroke-width="0.7"/>')
        a.append(f'<text x="{margin+(l+r)/2*scale:.3f}" y="{margin+(t+bt)/2*scale:.3f}" font-size="8" text-anchor="middle" fill="#111">{escape(ref)}</text>')
    a.append('</svg>'); path.write_text('\n'.join(a),encoding='utf-8')

if __name__=='__main__':
    if len(sys.argv)!=5: raise SystemExit('Usage: place_pb8.py SOURCE_ZIP FOOTPRINT_ROOT OUTPUT_DIR LOG_DIR')
    run(*(Path(s) for s in sys.argv[1:]))
