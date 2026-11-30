from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1]
s=json.loads((R/'experiments/release-review-v2/original-file-seals.json').read_text())
for f,h in s['files'].items(): assert hashlib.sha256((R/f).read_bytes()).hexdigest()==h,f
p=json.loads((R/'website/data.json').read_text()); assert len(p['summary']['curves'])==72
print('All72 original files and72 saved curves preserved.')
