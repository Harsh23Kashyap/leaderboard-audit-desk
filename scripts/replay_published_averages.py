"""Replay the released plotting convention; preserve the original per-topic replay separately."""
import csv
import json
from pathlib import Path
from scipy.stats import kendalltau

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT/'data/local/upstream'


def averages(path, field):
    values = {}
    with path.open() as handle:
        for row in csv.DictReader(handle):
            if row['topic'] == 'average':
                if row['runid'] in values:
                    raise ValueError('Duplicate published average')
                values[row['runid']] = float(row[field])
    return values


def main():
    original = json.loads((ROOT/'results/paper-score-replay.json').read_text())
    reference = averages(LOCAL/'runs/dl19.ndcg_cut10','ndcg_cut_10')
    rows = []
    for item in original['rows']:
        path = LOCAL/'Compatibility/Output'/('dl19.'+item['method']+'.compatibility')
        actual = averages(path,'compatibility')
        joined = sorted(set(reference)&set(actual))
        value = float(kendalltau([reference[k] for k in joined],[actual[k] for k in joined]).statistic)
        rows.append({'method':item['method'],'published_average_tau_b':value,'paper_printed':item['paper_printed'],
                     'matches_printed_precision':abs(value-item['paper_printed'])<=.0005,
                     'frozen_per_topic_replay_tau_b':item['tau_b'],'joined_systems':len(joined)})
    if len(rows)!=13:
        raise ValueError('All 13 methods required')
    result={'scope':'Post-score source diagnostic: released plot.py uses stored average rows; no upstream code executed.',
            'audit_policy_or_primary_outcomes_changed':False,'rows':rows}
    (ROOT/'results/published-average-replay.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(rows,indent=2))


if __name__=='__main__':main()
