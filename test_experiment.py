import random
import unittest
from model import Model
from experiment import run, resolve, event, make_case, CONDITIONS, UNKNOWN

class TestMemory(unittest.TestCase):
    def test_out_of_order(self):
        self.assertEqual(resolve([event('x','new',2,1,1),event('x','old',1,2,2)],'x')['value'],'new')
    def test_authority(self):
        self.assertEqual(resolve([event('x','official',2,2,1),event('x','rumour',2,1,2)],'x')['value'],'official')
    def test_deletion_and_absence(self):
        self.assertIsNone(resolve([event('x','old',1,1,1),event('x',None,2,1,2)],'x')['value'])
        self.assertIsNone(resolve([], 'x'))
    def test_ground_truth(self):
        rng = random.Random(42)
        for i in range(60):
            _,key,events,expected,_ = make_case(i,rng)
            record = resolve(events,key)
            self.assertEqual(record['value'] if record and record['value'] is not None else UNKNOWN, expected)
    def test_mock(self):
        result = run(Model('mock'),24)
        self.assertEqual(len(result['trials']),24*len(CONDITIONS))
        self.assertTrue(all(r['correct'] for r in result['trials']))
if __name__ == '__main__':
    unittest.main()
