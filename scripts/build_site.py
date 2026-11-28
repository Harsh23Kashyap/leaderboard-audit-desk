"""Build an aggregate-only website from the fixed study artifacts."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
site=ROOT/'website'
s=json.loads((ROOT/'results/summary.json').read_text())
p=json.loads((ROOT/'derived/source-profile.json').read_text())
replay=json.loads((ROOT/'results/published-average-replay.json').read_text())
profile={k:p[k] for k in ['human','gpt4o','llama_observations','llama_binary','common_pairs','common_topics']}
profile['top10_adjacent_score_ties']=sum(v['top10_adjacent_score_ties'] for rows in p['run_contracts'] for v in rows.values())
data={'schema_version':1,'summary':s,'profile':profile,'paper_replay':replay}
(site/'data.json').write_text(json.dumps(data,separators=(',',':'),allow_nan=False)+'\n')
raw=json.loads((ROOT/'results/topic-scores.json').read_text())
logs=json.loads((ROOT/'results/audit-logs.json').read_text())
case={'schema_version':1,'reference':raw['reference'],'audited':raw['audited'],'random0':raw['random']['0'],
      'audits':{mode:{method:{budget:[{'requested':r['requested'],'candidates':r['candidates'],'changed_grades':r['changed_grades']} for r in rows] for budget,rows in budgets.items()} for method,budgets in methods.items()} for mode,methods in logs['policies'].items()}}
(site/'cases.json').write_text(json.dumps(case,separators=(',',':'),allow_nan=False)+'\n')
editor=(site/'editor.html').read_text().replace('Public Sans','IBM Plex Sans')
(site/'editor.html').write_text(editor)
html=(site/'template.html').read_text().replace('<!--PAGE_STYLES-->',(site/'styles.css').read_text()).replace('<!--EDITOR-->',editor)
(site/'index.html').write_text(html)
print('Site evidence bytes:',(site/'data.json').stat().st_size,'; optional topic data:',(site/'cases.json').stat().st_size)
