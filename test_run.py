import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from run import run, ROOT, execute
from controls import clean, numbers, digest


class Tests(unittest.TestCase):
    def setUp(self):
        self.case=json.loads((ROOT/'example.json').read_text())
        self.row=self.case['records'][0]

    def test_order_and_blinding(self):
        calls=[]
        def fake(ins,data):
            calls.append(json.loads(data))
            self.assertNotIn("LATE-MARKER",data)
            self.assertNotIn("SEALED-MARKER",data)
            return "hand-off"
        results=run(self.case,fake)
        self.assertEqual(set(results),set(range(1,18)))
        for i,(role,call) in enumerate(zip(results,calls)):
            self.assertEqual('sponsor_assumptions' in call,role in (10,11,13,15,16,17))
            if i<2:
                self.assertNotIn('prior',call)
                self.assertNotIn("FORECAST-MARKER",str(call))
        self.assertIn('10',calls[12]['prior'])
        self.assertEqual(len(calls[-1]['prior']),16)

    def test_future_effective(self):
        self.row['effective']='2026-06-01'
        self.assertRaises(ValueError,clean,self.case)

    def test_mismatch(self):
        for key in ('product','approval','indication','version'):
            old=self.row[key]
            self.row[key]='different'
            self.assertRaises(ValueError,clean,self.case)
            self.row[key]=old

    def test_altered_snapshot(self):
        self.row['snapshot']+='tampered'
        self.assertRaises(ValueError,clean,self.case)

    def test_fabrication(self):
        self.row['quote']='Invented statement'
        self.assertRaises(ValueError,clean,self.case)

    def test_bad_decision(self):
        self.row['decision']='C1'
        self.assertRaises(ValueError,clean,self.case)

    def test_missing_date(self):
        del self.row['available']
        self.assertRaises(KeyError,clean,self.case)

    def test_duplicate(self):
        self.case['records'].append(self.row)
        self.assertRaises(ValueError,clean,self.case)

    def test_numbers(self):
        self.assertEqual(numbers(self.case['checks']),dict(unique=103,local=7,
            difference_pp=-5.0,schedule_gap_jpy=400,rnpv_jpy=0.0))

    def test_bad_numbers(self):
        for values in (dict(rates=[-1,10]),dict(prices=[float("nan"),2]),
                       dict(cohorts=[3,4,0]),dict(cash=[[1,2,44]],discount=.05)):
            self.assertRaises(ValueError,numbers,values)

    def test_offline(self):
        with tempfile.TemporaryDirectory() as d,patch('run.request') as api,patch('run.codex') as cli:
            out=Path(d)/'case'
            execute(self.case,out)
            api.assert_not_called()
            cli.assert_not_called()
            self.assertIn('Unmeasured',(out/'dashboard.html').read_text())
            self.assertRaises(FileExistsError,execute,self.case,out)

    def test_bad_model_citation(self):
        with tempfile.TemporaryDirectory() as d,patch('run.request',return_value='[P999]'):
            out=Path(d)/'case'
            execute(self.case,out,'api')
            self.assertEqual(json.loads((out/'audit.json').read_text())['Citation warnings']['17'],['P999'])

    def test_review(self):
        from score import score
        with tempfile.TemporaryDirectory() as d,patch('run.codex',return_value='[P1]'):
            out=Path(d)/'case'
            execute(self.case,out,'codex')
            score(out,3,4,minutes=15)
            self.assertIn('75.0%',(out/'reviewed.html').read_text())
            self.assertRaises(FileExistsError,score,out,3,4)
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'case'
            execute(self.case,out)
            self.assertRaises(ValueError,score,out,3,4)

    def test_rules(self):
        s=(ROOT/'TEAM.md').read_text()
        for term in ('human decisions pending','Hold','Japanese phrase','A–D','Assumption Challenge'):
            self.assertIn(term,s)
