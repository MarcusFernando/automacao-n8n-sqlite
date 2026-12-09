import concurrent.futures, sqlite3, tempfile, threading, time, unittest
from pathlib import Path
import relay

class QueueTest(unittest.TestCase):
    def test_consumer_recovers_pending_without_calling_original_id(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'q.db'
            self.assertEqual(relay.process(db,'x','livro',fail_until=1,base_delay=0)['status'],'pending')
            relay.consume(db, base_delay=0)
            self.assertEqual(relay.snapshot(db)['notices'],1)
            self.assertEqual(relay.snapshot(db)['queue'],0)

    def test_real_sqlite_lock_recovers_automatically(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'q.db'
            lock=sqlite3.connect(db)
            lock.execute('BEGIN EXCLUSIVE')
            timer=threading.Timer(.35, lambda: None)
            with concurrent.futures.ThreadPoolExecutor() as pool:
                future=pool.submit(relay.process,db,'x','livro')
                time.sleep(.35)
                lock.commit()
                self.assertEqual(future.result(timeout=5)['status'],'delivered')
            lock.close()

    def test_exhaustion_is_not_reprocessed(self):
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/'q.db'
            relay.process(db,'x','livro',fail_until=9,base_delay=0)
            relay.consume(db,base_delay=0)
            self.assertEqual(relay.consume(db,base_delay=0)['status'],'exhausted')
            self.assertIsNone(relay.consume(db,base_delay=0))
            self.assertEqual(relay.snapshot(db)['attempts'],3)
