"""Check the published data boundary and the authored browser example."""
from html.parser import HTMLParser
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
site = ROOT / 'website'
html = (site / 'index.html').read_text()
class Markup(HTMLParser):
    def __init__(self):
        super().__init__(); self.mains = 0; self.styles = 0
    def handle_starttag(self, tag, attrs):
        self.mains += tag == 'main'
        self.styles += tag == 'style' and dict(attrs).get('id') == 'ui-page-styles'
markup = Markup(); markup.feed(html)
assert markup.mains == 1 and markup.styles == 1
assert '<!--PAGE_STYLES-->' not in html and '<!--EDITOR-->' not in html
assert 'Target missed' in html
assert 'Codex assistance' not in html, 'site still credits an AI assistant'
assert 'aria-describedby="editor-help"' in html
assert 'getElementById("ui-page-styles")' in html
assert not re.search(r'/Users/|localhost:|file://|hf_[A-Za-z0-9]+|ghp_[A-Za-z0-9]+', html)
summary = json.loads((ROOT / 'results/summary.json').read_text())
data = json.loads((site / 'data.json').read_text())
assert data['summary'] == summary
cases = json.loads((site / 'cases.json').read_text())
assert len(cases['reference']['primary_topic_indices']) == 30
assert len(cases['reference']['topic_keys']) == 43
assert all(re.fullmatch(r'Q\d{2}', x) for x in cases['reference']['topic_keys'])
node = """import {example} from './website/toy.mjs';
const rows=[];for(const p of ['distant','shared'])for(const m of ['proposed','disagreement','exposure'])for(const n of [1,2])rows.push({p,m,n,value:await example(p,m,n)});console.log(JSON.stringify(rows));"""
rows = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', node], cwd=ROOT))
for row in rows:
    v = row['value']
    e = [1 / math.log2(r + 1) if r <= 10 else 0 for r in v['ranks']]
    d = [abs(a-b) for a,b in zip(v['a'],v['b'])]
    priority = d if row['m'] == 'disagreement' else e if row['m'] == 'exposure' else [a*b for a,b in zip(d,e)]
    selected = sorted(range(4),key=lambda i:(-priority[i],hashlib.sha256(f"clarke-audit-v1:authored-{row['p']}:{v['docs'][i]}".encode()).hexdigest()))[:row['n']]
    assert v['selected'] == selected
    for key,grades in [('baseScore',v['a']),('correctedScore',[v['human'][i] if i in selected else x for i,x in enumerate(v['a'])]),('humanScore',v['human'])]:
        ideal = sum(g/math.log2(i+2) for i,g in enumerate(sorted(grades,reverse=True)))
        actual = sum(g/math.log2(r+1) for g,r in zip(grades,v['ranks']) if r<=10)/ideal
        assert math.isclose(v[key],actual,rel_tol=1e-12)
print(f'Aggregate website boundary and {len(rows)} authored example settings passed.')
