"""Fetch the pinned numeric-file allowlist; leave every upstream byte local."""
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SELECTION = json.loads((ROOT/'sources/acquisition-selection.json').read_text())
BASE = 'https://raw.githubusercontent.com/Narabzad/llm-relevance-judgement-comparison/' + SELECTION['revision'] + '/'
LOCAL = ROOT/'data/local/upstream'
REUSE = {'data/qrels.dl19-passage.txt':'human.qrels',
         'raw qrels/gpt-4o/umbrela/umbrela_dl19.txt':'gpt4o.qrels',
         'raw qrels/llama3.2/umbrela/umbrella_llama3.2_dl19.txt':'llama.qrels'}


def check(body, item):
    if len(body) != item['size']:
        raise ValueError('Unexpected size: ' + item['path'])
    blob = hashlib.sha1(f'blob {len(body)}\0'.encode()+body).hexdigest()
    if blob != item['sha']:
        raise ValueError('Pinned Git blob hash mismatch: ' + item['path'])


def acquire(item):
    path = LOCAL/item['path']
    reused = path.exists()
    if reused:
        body = path.read_bytes()
    elif item['path'] in REUSE and (ROOT/'data/local'/REUSE[item['path']]).exists():
        body = (ROOT/'data/local'/REUSE[item['path']]).read_bytes()
        reused = True
    else:
        request = Request(BASE+quote(item['path']), headers={'User-Agent':'bounded-research-audit', 'Accept-Encoding':'identity'})
        with urlopen(request, timeout=60) as response:
            body = response.read(item['size']+1)
    check(body, item)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
    return {'path':item['path'], 'source_url':BASE+quote(item['path']), 'bytes':len(body),
            'git_blob_sha1':item['sha'], 'sha256':hashlib.sha256(body).hexdigest(), 'reused':reused}


def main():
    files = SELECTION['files']
    if sum(item['size'] for item in files) > SELECTION['cap_bytes']:
        raise ValueError('Planned files exceed acquisition cap')
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(acquire, files))
    manifest = {'revision':SELECTION['revision'], 'cap_bytes':SELECTION['cap_bytes'],
                'unique_numeric_file_bytes':sum(item['bytes'] for item in results),
                'new_full_file_body_bytes_this_run':sum(item['bytes'] for item in results if not item['reused']),
                'byte_scope':'This numeric-file acquisition; excludes earlier source reading/format probes.',
                'files':results, 'upstream_files_published':False, 'system_scores_computed':False}
    (ROOT/'sources/acquisition-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps({k:v for k,v in manifest.items() if k!='files'},indent=2))


if __name__ == '__main__':
    main()
