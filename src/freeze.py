"""Verify original frozen bytes and the narrowly declared post-score parser correction."""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(allow_missing_private=False):
    fixes = {}
    ledger = ROOT/'post-score-code.sha256'
    if ledger.exists():
        fixes = dict(line.split('  ',1)[::-1] for line in ledger.read_text().splitlines())
        for name, expected in fixes.items():
            if digest(ROOT/name) != expected:
                raise ValueError('Changed declared parser correction: '+name)
    for ledger_name in ['protocol-before-score.sha256','code-before-score.sha256']:
        for line in (ROOT/ledger_name).read_text().splitlines():
            expected, name = line.split('  ',1)
            path = ROOT/name
            if allow_missing_private and name.startswith('data/local/') and not path.exists():
                continue
            if path.exists() and digest(path) == expected:
                continue
            archived = ROOT/'provenance/frozen-code'/name
            if name in fixes and archived.exists() and digest(archived) == expected:
                continue
            raise ValueError('Frozen input/code mismatch: '+name)
