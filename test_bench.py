import unittest,json
from bench import plan,parse
from run import ROOT

class TestBenchmark(unittest.TestCase):
    def test_usage(self):
        s='{"type":"item.completed","item":{"type":"agent_message","text":"ok"}}\n{"type":"turn.completed","usage":{"input_tokens":10,"cached_input_tokens":8,"output_tokens":4}}'
        reply,stats=parse(s)
        self.assertEqual(reply,'ok')
        self.assertEqual(stats['input_tokens'],10)
        self.assertEqual(stats['cached_input_tokens'],8)
        self.assertIsNone(stats['reasoning_output_tokens'])
        self.assertRaises(RuntimeError,parse,'{"type":"turn.failed"}')
    def test_arms(self):
        case=json.loads((ROOT/'example.json').read_text())
        self.assertRaises(ValueError,plan,case,1,None)
        case['records']=[case['records'][0]]
        for n in [1,5,17]:
            calls=[]
            def fake(role,ins,data):
                calls.append(json.loads(data))
                return 'mock'
            plan(case,n,fake)
            self.assertEqual(len(calls),n)
            self.assertEqual(len(calls[-1]['prior']),n-1)
