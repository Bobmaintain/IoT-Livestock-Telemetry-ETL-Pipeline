import tempfile
import unittest
import pandas as pd

from pathlib import Path
from livestock_etl.config import Settings
from livestock_etl.pipeline import run_pipeline
from livestock_etl.database import load_to_database


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory() 
        root = Path(self.tmp.name) 
        self.input=root/'input.csv'
        
        rows = [[1, '2026-01-01T00:00:00Z', 30,100,38.5],
                [1, '2026-01-01T00:00:00Z', 30,100,38.5],
                [None, '2026-01-01T00:01:00Z', 25,90,38.7],
                [2, 'bad-date', 25,90,38.7],
                [3, '2026-01-01T00:02:00Z', 25,90,99.0],
                [4.5, '2026-01-01T00:03:00Z', 25,90,38.8],
                [4, '2026-01-01T00:04:00Z', 25,90.5,38.8]]
        
        cols = ['animal_id', 'log_timestamp', 'rumination_time_mins', 'step_count', 'body_temp_c'] 
        
        pd.DataFrame(rows, columns=cols).to_csv(self.input, index=False)
        
        self.settings = Settings(self.input, root/'out', root/'bad', f"sqlite:///{root/'test.db'}")
        
    def tearDown(self): 
        self.tmp.cleanup()
        
    def test_quality_rules(self):
        r = run_pipeline(self.settings) 
        self.assertEqual(r['metrics']['input_records'], 7) 
        self.assertEqual(r['metrics']['curated_records'], 3) 
        self.assertEqual(r['metrics']['duplicate_records'], 1) 
        self.assertEqual(r['metrics']['rejected_records'], 4) 
        self.assertEqual(int(r['data'].temperature_anomaly.sum()), 1) 
        self.assertTrue(r['data'].activity_data_quality_flag.any())
        
    def test_sqlite_load(self):
      r = run_pipeline(self.settings) 
      self.assertEqual(load_to_database(r['data'], self.settings.database_url), 3)

if __name__=='__main__':
    unittest.main()
