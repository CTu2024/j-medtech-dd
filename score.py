"""Append human adjudication to a completed model run without rerunning it."""
import argparse
import json
import math
from pathlib import Path


def score(folder, supported, audited, cost=None, minutes=None):
    report=json.loads((folder/'audit.json').read_text(encoding='utf8'))
    if report['Mode'] not in ('codex','api') or not (0 <= supported <= audited and audited > 0):
        raise ValueError('Requires a live run and valid adjudicated counts')
    for x in (cost,minutes):
        if x is not None and (not math.isfinite(x) or x<0):
            raise ValueError('Expected finite non-negative values')
    doc=(folder/'dashboard.html').read_text(encoding='utf8')
    for name,value in [('Accuracy (reviewer-scored)',f'{supported}/{audited} ({100*supported/audited:.1f}%)'),
                       ('Errors',audited-supported),('Cost USD',cost),('Human minutes',minutes)]:
        if value is not None:
            doc=doc.replace(f'<th>{name}</th><td>Unmeasured',f'<th>{name}</th><td>{value}')
    with (folder/'reviewed.html').open('x',encoding='utf8') as f:
        f.write(doc)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('folder',type=Path)
    ap.add_argument('supported',type=int)
    ap.add_argument('audited',type=int)
    ap.add_argument('--cost',type=float)
    ap.add_argument('--minutes',type=float)
    a=ap.parse_args()
    score(a.folder,a.supported,a.audited,a.cost,a.minutes)
