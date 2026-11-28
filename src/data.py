"""Preserve contradictory released observations instead of choosing a favorable grade."""
from collections import defaultdict, Counter
from pathlib import Path
import json
import math
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT/'data/local/upstream'


def read_judgments(path, unique=False, maximum=3):
    values = defaultdict(list)
    lines = 0
    for line in Path(path).read_text().splitlines():
        lines += 1
        cells = line.split()
        if len(cells) != 4:
            raise ValueError(f'Malformed judgment line {lines}')
        grade = float(cells[3])
        if not math.isfinite(grade) or not grade.is_integer() or not 0 <= grade <= maximum:
            raise ValueError(f'Invalid judgment grade on line {lines}')
        values[(cells[0], cells[2])].append(int(grade))
    conflicts = sum(len(set(v)) > 1 for v in values.values())
    if unique and conflicts:
        raise ValueError('Conflicting canonical-source labels')
    return dict(values), {'records':lines, 'unique_pairs':len(values), 'topics':len({q for q, _ in values}),
                          'extra_records':lines-len(values), 'conflicting_pairs':conflicts,
                          'maximum_records_per_pair':max(map(len, values.values()), default=0),
                          'records_per_pair_histogram':dict(Counter(map(len, values.values())))}


def read_run(path, topics):
    records = defaultdict(list)
    for line in Path(path).read_text().splitlines():
        cells = line.split()
        if len(cells) != 6:
            raise ValueError('Malformed run record')
        qid, _, document, rank, score, _ = cells
        rank, score = int(rank), float(score)
        if rank < 0 or not math.isfinite(score):
            raise ValueError('Invalid rank/score')
        if qid in topics:
            records[qid].append((rank, document, score))
    top, contracts = {}, {}
    for qid in topics:
        rows = records[qid]
        if not rows:
            raise ValueError('Missing required topic in run')
        if len({r for r, _, _ in rows}) != len(rows) or len({d for _, d, _ in rows}) != len(rows):
            raise ValueError('Duplicate ranks or documents')
        rows.sort(key=lambda row: row[0])
        first = rows[0][0]
        if first not in (0, 1) or [r for r, _, _ in rows] != list(range(first, first+len(rows))):
            raise ValueError('Noncontiguous declared source ranks')
        top[qid] = [d for _, d, _ in rows[:10]]
        contracts[qid] = {'documents':len(rows), 'rank_start':first,
                          'adjacent_score_ties':sum(a[2] == b[2] for a, b in zip(rows, rows[1:])),
                          'top10_adjacent_score_ties':sum(a[2] == b[2] for a, b in zip(rows[:10], rows[1:10])),
                          'score_order_reversals':sum(a[2] < b[2] for a, b in zip(rows, rows[1:]))}
    return top, contracts


def load():
    selection = json.loads((ROOT/'sources/acquisition-selection.json').read_text())
    split = json.loads((ROOT/'data/local/topic-split.json').read_text())
    topics = split['diagnostic'] + split['heldout']
    human, hm = read_judgments(LOCAL/'data/qrels.dl19-passage.txt', unique=True)
    base, am = read_judgments(LOCAL/'raw qrels/gpt-4o/umbrela/umbrela_dl19.txt', unique=True)
    observations, bm = read_judgments(LOCAL/'raw qrels/llama3.2/umbrela/umbrella_llama3.2_dl19.txt')
    binary, binmeta = read_judgments(LOCAL/'raw qrels/llama3.2/binary/binary_llama3.2_dl19.txt', unique=True, maximum=1)
    keys = set(human) & set(base) & set(observations)
    if not keys <= set(binary):
        raise ValueError("Binary sensitivity lacks required pairs before scoring")
    systems = selection['exposure_systems'] + selection['heldout_systems']
    runs, run_contracts = [], []
    for path in systems:
        ranked, contract = read_run(LOCAL/path, topics)
        runs.append(ranked); run_contracts.append(contract)
    cases = []
    for qid in topics:
        docs = sorted(d for q, d in keys if q == qid)
        lookup = {d:i for i, d in enumerate(docs)}
        exposure = np.zeros(len(docs))
        positions = []
        for system, run in enumerate(runs):
            indices = [lookup.get(d, -1) for d in run[qid]]
            positions.append(indices)
            if system < 5:
                for rank, index in enumerate(indices):
                    if index >= 0:
                        exposure[index] += 1 / (5 * math.log2(rank + 2))
        cases.append({'topic':qid, 'split':'diagnostic' if qid in split['diagnostic'] else 'heldout',
                      'documents':docs, 'human':np.array([human[(qid,d)][0] for d in docs]),
                      'base':np.array([base[(qid,d)][0] for d in docs]),
                      'auxiliary':{'mean':np.array([np.mean(observations[(qid,d)]) for d in docs]),
                                   'first':np.array([observations[(qid,d)][0] for d in docs]),
                                   'last':np.array([observations[(qid,d)][-1] for d in docs]),
                                   'binary':np.array([binary[(qid,d)][0] for d in docs])},
                      'exposure':exposure, 'positions':positions})
    report = {'human':hm, 'gpt4o':am, 'llama_observations':bm, 'llama_binary':binmeta,
              'common_pairs':len(keys), 'common_topics':len({q for q, _ in keys}),
              'system_paths':systems, 'run_contracts':run_contracts,
              'full_raw_inputs_published':False, 'profile_contains_system_scores':False}
    return cases, report
