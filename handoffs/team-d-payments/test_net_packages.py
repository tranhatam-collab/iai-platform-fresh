from pathlib import Path
from unittest import TestCase,main
import verify_net_packages as op
import os
ROOT=Path(os.environ["PACK_ROOT"])
class UploadChecks(TestCase):
    def setUp(self):
        self.rows={}
        self.writes=[]
        self.n=0
    def mock(self,sku,file=None):
        self.n+=1
        _,size,digest=op.PACKAGES[sku]
        if file is None:
            return self.rows.get(sku, {"exists":False,**({"sku":sku} if sku!="f3" else {})})
        self.assertTrue(file.exists())
        self.assertEqual(op.hashlib.sha256(file.read_bytes()).hexdigest(), digest)
        self.writes.append(sku)
        data=dict(sha256=digest, size=str(size))
        self.rows[sku]=dict(exists=True,sku=sku,key=op.key(sku),meta=data,size=size)
        return dict(sku=sku,key=op.key(sku),**data)
    def run_op(self):
        return op.execute(ROOT,upload=True,request=self.mock)
    def test_upload_and_resume(self):
        out=self.run_op()
        self.assertEqual(list(out),list(op.ORDER))
        self.assertEqual(self.writes,list(op.ORDER))
        self.assertTrue(all(v=='match' for v in self.run_op().values()))
        self.assertEqual(len(self.writes),7)
    def test_read_only(self):
        self.assertTrue(all(v=='absent' for v in op.execute(ROOT,request=self.mock).values()))
        self.assertFalse(self.writes)
    def test_no_overwrite_when_only_r2_exists(self):
        self.rows['k1']=dict(sku='k1',exists=True,meta=None,key=op.key('k1'),size=op.PACKAGES['k1'][1])
        with self.assertRaises(RuntimeError): self.run_op()
        self.assertFalse(self.writes)
    def test_r2_all_get_and_crc(self):
        calls=[]
        def get(args, **kwargs):
            sku=op.ORDER[len(calls)]
            self.assertEqual(args,['wrangler','r2','object','get','tranhatam-net-files/'+op.key(sku),'--remote','--pipe'])
            calls.append(sku)
            return op.subprocess.CompletedProcess(args,0,(ROOT/op.PACKAGES[sku][0]).read_bytes())
        out=op.read_r2(ROOT,get)
        self.assertEqual(calls,list(op.ORDER))
        self.assertEqual(sum(row['entries'] for row in out.values()),408)
    def test_same_size_corruption_and_get_failure(self):
        for status in (0,1):
            calls=[]
            def get(args,**kwargs):
                calls.append(args[3])
                return op.subprocess.CompletedProcess(args,status,b'x'*op.PACKAGES['f3'][1])
            with self.assertRaises(RuntimeError): op.read_r2(ROOT,get)
            self.assertEqual(calls,['get'])
    def test_last_conflict_stops_all(self):
        self.rows['p11']=dict(exists=True,sku='p11',key=op.key('p11'),meta={'sha256':'X'},size=9)
        with self.assertRaises(RuntimeError): self.run_op()
        self.assertFalse(self.writes)
    def test_orphan(self):
        self.rows['k3']=dict(sku='k3',exists=False,meta={'sha256':'Y'})
        with self.assertRaises(RuntimeError): self.run_op()
        self.assertFalse(self.writes)
    def test_race(self):
        def during(sku,file=None):
            if self.n==7: self.rows['f3']=dict(exists=True,key='bad',size=2)
            return self.mock(sku,file)
        with self.assertRaises(RuntimeError): op.execute(ROOT,upload=True,request=during)
        self.assertFalse(self.writes)
    def test_wrong_receipt(self):
        def wrong(sku,file=None):
            res=self.mock(sku,file)
            if file: res['sha256']='bad'
            return res
        with self.assertRaises(RuntimeError):op.execute(ROOT,upload=True,request=wrong)
        self.assertEqual(self.writes,['f3'])
    def test_interruption_readback(self):
        def fail(sku,file=None):
            res=self.mock(sku,file)
            if file: self.rows.clear()
            return res
        with self.assertRaises(RuntimeError): op.execute(ROOT,upload=True,request=fail)
        self.assertEqual(self.writes,['f3'])
    def test_unauth(self):
        with self.assertRaises(RuntimeError):op.verified('k2',{'error':'admin_closed'})
    def test_wrong_sku(self):
        with self.assertRaises(RuntimeError):op.verified('k3',{'exists':False,'sku':'k2'})
if __name__=='__main__': main()
