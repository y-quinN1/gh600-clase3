import tempfile
import unittest
from pathlib import Path
import demo

class TestDemo(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.path=Path(self.tmp.name)/'test.sqlite'; self.db=demo.connect(self.path)
    def tearDown(self):
        self.db.close(); self.tmp.cleanup()
    def test_context(self):
        result=demo.context_demo(self.db,Path(self.tmp.name)/'out')
        self.assertEqual(set(result['seleccion']['ids']),{'M02','M03'})
        self.assertLess(result['seleccion']['caracteres_prompt'],result['historial']['caracteres_prompt'])
    def test_checkpoint(self):
        s=demo.init_task(self.db,'A'); self.assertTrue(demo.advance(self.db,s,'tester','observación'))
        self.db.close(); self.db=demo.connect(self.path)
        self.assertEqual(demo.read(self.db,'A')['step'],1)
        file=Path(self.tmp.name)/'checkpoint.json'; demo.export_state(self.db,'A',file)
        with demo.connect(Path(self.tmp.name)/'other.sqlite') as other:
            self.assertEqual(demo.import_state(other,file),demo.read(self.db,'A'))
    def test_conflict(self):
        s=demo.init_task(self.db,'A')
        with demo.connect(self.path) as b:
            t=demo.read(b,'A'); self.assertTrue(demo.advance(self.db,s,'A','evidence A')); self.assertFalse(demo.advance(b,t,'B','obsolete'))
            self.assertTrue(demo.advance(b,demo.read(b,'A'),'B','new evidence'))
        self.assertEqual(demo.read(self.db,'A')['version'],2)
        self.assertEqual([x['result'] for x in self.db.execute('SELECT result FROM events ORDER BY seq')],['accepted','conflict','accepted'])
    def test_complete(self):
        demo.init_task(self.db,'A')
        for _ in demo.STEPS: demo.advance(self.db,demo.read(self.db,'A'),'A','evidence')
        self.assertFalse(demo.next_step(self.db,'A'))
        self.assertEqual(demo.read(self.db,'A')['version'],3)

if __name__=='__main__': unittest.main()
