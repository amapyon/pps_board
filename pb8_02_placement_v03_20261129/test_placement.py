import json,sys,tempfile,unittest
from pathlib import Path
import place_pb8 as p
class Test(unittest.TestCase):
    def test_source(self):
        with tempfile.TemporaryDirectory() as d:
            b,pins,_,_=p.load_source(SOURCE,Path(d))
        self.assertEqual(len(b),53);self.assertEqual(len(pins),246)
        self.assertEqual({r['Ref'] for r in b},set(PLAN['positions']))
    def test_measured_geometry(self):
        # Actual prior PCB courtyard envelopes. Copper envelopes are independently
        # checked by pcbnew at runtime, not inferred from courtyard here.
        geo={}
        for r,angles in PLAN['geometry'].items():
            for a,b in angles.items():
                geo[r,int(a)]=(tuple(b),(0,0,0,0))
        result,_=p.place_trial(geo,{'J1':3.675,'J2':3.675},81.28)
        self.assertEqual(len(result),53)
        for r,v in result.items():
            for r2,v2 in result.items():
                if r!=r2:self.assertFalse(p.overlap(v[3],v2[3]),(r,r2))
    def test_distance_targets(self):
        d={(a,b,n):new for a,b,n,old,alt,new,t in PLAN['distance_comparison']}
        self.assertLess(d['U201','C201','REG_IN'],3)
        self.assertLess(d['U101','C205','3V3'],3)
        self.assertLess(d['F307','R303','CC1_PC_RD'],5)
        self.assertLess(d['F308','R304','CC2_PC_RD'],5)
if __name__=='__main__':
    SOURCE=Path(sys.argv.pop(1));PLAN=json.loads(p.PLAN_PATH.read_text(encoding='utf-8'));unittest.main()
