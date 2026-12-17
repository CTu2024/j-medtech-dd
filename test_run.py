import unittest,json
from run import run,ROOT
class Tests(unittest.TestCase):
    def test_order(self):
        calls=[]
        def fake(ins,data):
            calls.append(json.loads(data)['prior'])
            return 'fake'
        results=run('fictional',fake)
        self.assertEqual(set(results),set(range(1,18)))
        self.assertEqual(calls[:2],[{},{}])
        self.assertNotIn('14',calls[11])
        self.assertIn('11',calls[13])
        self.assertEqual(len(calls[-1]),16)
    def test_rules(self):
        s=(ROOT/'TEAM.md').read_text()
        for term in ('human decisions pending','Hold','Japanese phrase','A–D','Assumption Challenge'):
            self.assertIn(term,s)
