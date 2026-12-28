"""Standard-library checks: exact source, shared-pad rules, synthetic geometry only."""
import tempfile,sys,unittest
from pathlib import Path
import place_pb8 as p
class Test(unittest.TestCase):
    def test_geometry(self):
        self.assertTrue(p.overlap((0,0,1,1),(1.1,0,2,1)))
        self.assertFalse(p.overlap((0,0,1,1),(1.3,0,2,1)))
        self.assertFalse(p.inside((0,0,1,1),76.2))
    def test_shared_pads(self):
        exp={'A1':'GND','B12':'GND','A4':'V','B9':'V','A9':'V','B4':'V','A12':'GND','B1':'GND','SH':'GND','A5':'CC'}
        self.assertEqual(p.pad_assignment('J1',['A1','A4','A9','A12','SH','A5'],exp)['A4'],'V')
        with self.assertRaises(RuntimeError): p.pad_assignment('J1',['A1','A4','A9','A12','SH'],exp)
        with self.assertRaises(RuntimeError): p.pad_assignment('J1',['A1','A4','A9','A12','SH','A5'],dict(exp,B12='WRONG'))
    def test_source_and_synthetic(self):
        with tempfile.TemporaryDirectory() as d:
            b,pins,_,_=p.load_source(SOURCE,Path(d))
        self.assertEqual(len(b),53);self.assertEqual(len(pins),246)
        geo={}
        for row in b:
            r=row['Ref']; w,h=2.5,1.5
            if r in ('J501','J502'):
                for a in (0,90,180,270):geo[r,a]=((-1.6,-1.6,1.6,62.56),(-.9,-.9,.9,61.86))
                continue
            if r in ('J1','J2'):
                for a in (0,90,180,270):
                    if a==180:geo[r,a]=((-5.2,-4.2,5.2,5.5),(-4.8,-2.5,4.8,4.5))
                    else:geo[r,a]=((-5.2,-5.5,5.2,4.2),(-4.8,-4.5,4.8,2.5))
                continue
            if r=='U101':w=h=10.2
            elif r in ('SW201','SW301'):w,h=7.5,5.6
            elif r=='R401':w,h=7.7,3.9
            elif r=='U401':w,h=6.3,3.6
            elif r=='J301':w,h=3.2,11
            elif r=='J403':w,h=3.2,8.3
            elif r=='J402':w,h=3.2,5.9
            elif r=='JP401':w,h=5.9,8.3
            elif r=='D203':w,h=5.8,3.2
            elif r=='U201':w,h=4,3.4
            for a in (0,90,180,270):
                ww,hh=(w,h) if a%180==0 else (h,w)
                geo[r,a]=((-ww/2,-hh/2,ww/2,hh/2),(-ww/2+.1,-hh/2+.1,ww/2-.1,hh/2-.1))
        # First viable trial, not a proof of minimum length or actual footprints.
        result=None
        for length in p.LENGTHS:
            result,reason=p.place_trial(geo,{'J1':3.675,'J2':3.675},length)
            print(f'Synthetic {length}: {reason}')
            if result: break
        self.assertIsNotNone(result,reason);self.assertEqual(len(result),53)
        self.assertAlmostEqual(result['J502'][0]-result['J501'][0],17.78)
        self.assertAlmostEqual(result['J502'][1],p.PIN1_Y)
        for r,x in result.items():
            self.assertTrue(p.inside(x[4],length))
            for r2,y in result.items():
                if r!=r2:self.assertFalse(p.overlap(x[3],y[3]),(r,r2))
        self.assertIsNone(p.place_trial(geo,{'J1':3.675,'J2':3.675},60)[0])
        self.assertEqual(result['J2'][2],180)
        self.assertEqual(result['J1'][2],0)
if __name__=='__main__':
    SOURCE=Path(sys.argv.pop(1));unittest.main()
