import tempfile
import unittest
import sqlite3
from pathlib import Path
from run import load,sample_batches
class PipelineTests(unittest.TestCase):
    def test_incremental_quality(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/"warehouse.db"
            records=sample_batches()
            self.assertEqual(len(load(records,db)),1)
            load(records,db)
            with sqlite3.connect(db) as c:
                self.assertEqual(c.execute("SELECT COUNT(*) FROM tracks").fetchone()[0],100)
                self.assertEqual(c.execute("SELECT popularity FROM tracks WHERE track_id='T000'").fetchone()[0],min(100,records[0]["popularity"]+5))
if __name__=="__main__": unittest.main()
