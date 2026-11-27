import unittest
import json, pathlib, sys
from datetime import datetime

# Ensure project root is on path
PROJECT_ROOT = pathlib.Path(r'C:\Users\atoma\Downloads\New folder\AccessAble')
sys.path.append(str(PROJECT_ROOT.parent))

from AccessAble.engine import InferenceEngine
from AccessAble.db.storage import Storage
from AccessAble.report.generator import generate_pdf_report

class TestFullPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Engine with rules
        rules_path = PROJECT_ROOT / 'rules.json'
        cls.engine = InferenceEngine(str(rules_path))
        # Load sample data
        with open(PROJECT_ROOT / 'data' / 'sample_assessment.json', 'r', encoding='utf-8') as f:
            cls.sample = json.load(f)
        # In‑memory DB for isolation
        cls.storage = Storage(':memory:')

    def test_end_to_end_flow(self):
        # 1. Run inference
        facts, fired = self.engine.run(self.sample)
        self.assertTrue(fired)  # at least one rule should fire
        # 2. Persist assessment
        ts = datetime.now().isoformat()
        aid = self.storage.save_assessment(ts, self.sample, facts.to_dict(), fired)
        self.assertIsInstance(aid, int)
        # 3. Generate PDF
        pdf_bytes = generate_pdf_report(ts, self.sample, facts, fired)
        self.assertTrue(isinstance(pdf_bytes, (bytes, bytearray)))
        self.assertGreater(len(pdf_bytes), 500)  # sanity size check
        # 4. Retrieve from DB and verify round‑trip
        assessments = self.storage.list_assessments()
        self.assertEqual(len(assessments), 1)
        self.assertEqual(assessments[0]['id'], aid)
        self.assertEqual(assessments[0]['results'], facts.to_dict())

if __name__ == '__main__':
    unittest.main()
