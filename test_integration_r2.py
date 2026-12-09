import json, os, signal, sqlite3, subprocess, sys, tempfile, time, unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import relay

class RealProcesses(unittest.TestCase):
    def test_interrupt_consumer_then_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/'db'; relay.process(db,'x','livro',1,base_delay=1)
            cmd=[sys.executable,'relay.py','--db',str(db),'--consume','--duration','3']
            p=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
            time.sleep(.2); p.kill(); p.communicate(timeout=5)
            self.assertEqual(p.returncode,-signal.SIGKILL)
            self.assertEqual(relay.snapshot(db)['queue'],1)
            r=subprocess.run(cmd,capture_output=True,text=True,timeout=10,check=True)
            self.assertEqual(json.loads(r.stdout.strip())['status'],'delivered')
            self.assertEqual(relay.snapshot(db),{'records':1,'notices':1,'queue':0,'attempts':2})
    def test_concurrent_consumers(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/'db'; relay.process(db,'x','livro',1,base_delay=0)
            with ThreadPoolExecutor(max_workers=20) as pool:
                results=list(pool.map(lambda _:relay.consume(db,base_delay=0),range(20)))
            self.assertEqual(sum(x is not None for x in results),1)
            self.assertEqual(relay.snapshot(db),{'records':1,'notices':1,'queue':0,'attempts':2})
    def test_due_delay_and_exhaustion(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/'db'; relay.process(db,'x','livro',9,base_delay=.4)
            self.assertIsNone(relay.consume(db,base_delay=.4))
            time.sleep(.45); self.assertEqual(relay.consume(db,base_delay=.1)['status'],'pending')
            self.assertIsNone(relay.consume(db,base_delay=.1))
            time.sleep(.25); self.assertEqual(relay.consume(db)['status'],'exhausted')
            self.assertIsNone(relay.consume(db)); self.assertEqual(relay.snapshot(db)['attempts'],3)

if __name__=='__main__': unittest.main(verbosity=2)
