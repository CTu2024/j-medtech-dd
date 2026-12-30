"""Offline prompt propagation regression; not a live regulatory validation."""
import pathlib, sys, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from runner import load_config, make_prompt

class RegulatoryPrecedentGate(unittest.TestCase):
    def test_all_roles_receive_mandatory_gate_even_with_selective_route(self):
        _, domain=load_config(ROOT)
        for role, phase in [('red-team','red-first'),('evidence-verifier','verifier-first'),('lead-dd','draft'),('evidence-verifier','audit'),('evidence-verifier','final-audit')]:
            with self.subTest(role=role,phase=phase):
                prompt,_=make_prompt(ROOT,domain,role,'S01 synthetic authorized packet','synthetic test only',phase,route=[])
                for term in ('Product-specific regulatory precedent gate','same-jurisdiction precedents','trial phase labels','NOT VERIFIED','do not browse','REVISE or BLOCK','unnecessarily conservative assumptions'):
                    self.assertIn(term,prompt)
                if phase in ('red-first','verifier-first'):
                    self.assertNotIn('Prior work products',prompt)
    def test_regulatory_register_and_critical_gate_present(self):
        self.assertIn('Actual preapproval studies',(ROOT/'templates/regulatory-precedent.md').read_text())
        self.assertIn('Product-specific regulatory precedent',(ROOT/'templates/critical-risk-gate.md').read_text())
