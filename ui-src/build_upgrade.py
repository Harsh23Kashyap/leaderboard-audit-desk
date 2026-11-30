"""Package a retrospective review desk without rebuilding scientific outputs."""
from pathlib import Path
import base64,hashlib,json,shutil,subprocess
R=Path(__file__).resolve().parents[1]; S=R/'site-v2'
if S.exists(): shutil.rmtree(S)
S.mkdir()
for name in subprocess.check_output(['git','ls-files','-z','website'],cwd=R).decode().split('\0'):
 if not name: continue
 source=R/name; relative=source.relative_to(R/'website'); target=S/'original'/relative
 target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(subprocess.check_output(['git','show','HEAD:'+name],cwd=R))
 if relative.parts[0]=='fonts':
  target=S/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(subprocess.check_output(['git','show','HEAD:'+name],cwd=R))
raw=(R/'website/data.json').read_bytes();(S/'data.json').write_bytes(raw)
sha=hashlib.sha256(raw).hexdigest()
css=(R/'website/styles.css').read_text()+(R/'ui-src/review.css').read_text()
integrity='sha256-'+base64.b64encode(hashlib.sha256((R/'ui-src/review.mjs').read_bytes()).digest()).decode()
html=(R/'ui-src/template.html').read_text().replace('REVIEW_INTEGRITY',integrity).replace('<!--CSS-->',css).replace('<!--EDITOR-->',(R/'website/editor.html').read_text()).replace('EVIDENCE_SHA',sha)
(S/'index.html').write_text(html)
shutil.copy(R/'ui-src/review.mjs',S/'review.mjs');shutil.copy(R/'website/favicon.svg',S/'favicon.svg')
print('Built review desk; evidence SHA256',sha)
