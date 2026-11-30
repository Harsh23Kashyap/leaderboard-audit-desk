from pathlib import Path
import json,hashlib,subprocess
R=Path(__file__).resolve().parents[1]
s=json.loads((R/'experiments/release-review-v2/original-file-seals.json').read_text())
b=json.loads((R/'experiments/release-review-v2/original-git-blob-seals.json').read_text())
for f,h in s['files'].items():
 git_bytes=subprocess.check_output(['git','show','HEAD:'+f],cwd=R)
 assert hashlib.sha256(git_bytes).hexdigest()==b['files'][f],f
 working=(R/f).read_bytes()
 assert hashlib.sha256(working).hexdigest()==h or working==git_bytes,f
p=json.loads((R/'website/data.json').read_text()); assert len(p['summary']['curves'])==72
print('All72 original local/blob seals and72 saved curves preserved.')
