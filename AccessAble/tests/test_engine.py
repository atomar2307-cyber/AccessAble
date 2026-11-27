import unittest
import json
import pathlib
import sys
# Add project path
sys.path.append(r'C:\Users\atoma\Downloads\New folder\AccessAble')
from engine import InferenceEngine

class TestInferenceEngine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Load engine with rules
        rules_path = pathlib.Path(r'C:\Users\atoma\Downloads\New folder\AccessAble\rules.json')
        cls.engine = InferenceEngine(str(rules_path))
        # Load sample data
        with open(r'C:\Users\atoma\Downloads\New folder\AccessAble\data\sample_assessment.json') as f:
            cls.sample = json.load(f)

    def test_engine_runs_and_fires_rules(self):
        facts, fired = self.engine.run(self.sample)
        # Ensure we get a FactBase and at least one fired rule
        self.assertTrue(hasattr(facts, 'to_dict'))
        self.assertIsInstance(fired, list)
        self.assertGreaterEqual(len(fired), 1)
        # Check that overall accessibility is evaluated
        overall = facts.get('accessibility.overall').value
        self.assertIn(overall, ('True', 'False', 'Unknown'))

if __name__ == '__main__':
    unittest.main()
