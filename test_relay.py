import tempfile, unittest
from pathlib import Path
from relay import process, snapshot

class RelayTest(unittest.TestCase):
    def test_retry_duplicate_and_failure_queue(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / 'relay.db'
            self.assertEqual(process(db, 'evt-1', 'livro', fail_until=1)['status'], 'pending')
            self.assertEqual(process(db, 'evt-1', 'livro', fail_until=1)['status'], 'delivered')
            self.assertEqual(process(db, 'evt-1', 'livro', fail_until=1)['status'], 'duplicate')
            s = snapshot(db)
            self.assertEqual(s['records'], 1)
            self.assertEqual(s['notices'], 1)
            self.assertEqual(s['queue'], 0)
            self.assertEqual(s['attempts'], 2)

    def test_conflicting_payload_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            db = Path(d) / 'relay.db'
            process(db, 'evt-2', 'livro')
            with self.assertRaises(ValueError):
                process(db, 'evt-2', 'revista')

    def test_non_book_classification(self):
        with tempfile.TemporaryDirectory() as d:
            result = process(Path(d) / 'relay.db', 'evt-3', 'lapis')
            self.assertEqual(result['category'], 'outros')

if __name__ == '__main__': unittest.main()
