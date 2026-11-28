"""Replay a fixed audit budget; preserve undefined cells and held-out system boundaries."""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path
from time import perf_counter
import numpy as np
from scipy.stats import kendalltau

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data import load, LOCAL
from src.core import budget_count, select_keys, ReplayOracle, repair, ideal_dcg, ndcg, score_error

PERCENTS = [0, 1, 2, 5, 10, 20]
METHODS = ['disagreement', 'exposure', 'proposed']
MODES = ['mean', 'first', 'last', 'binary']
HELDOUT_SYSTEMS = list(range(5, 10))


def save(path, value):
    path.write_text(json.dumps(value, separators=(',', ':'), allow_nan=False,
                               default=lambda x: x.tolist())+'\n')


def check_freeze():
    for name in ['protocol-before-score.sha256', 'code-before-score.sha256']:
        for line in (ROOT/name).read_text().splitlines():
            expected, path = line.split('  ', 1)
            if hashlib.sha256((ROOT/path).read_bytes()).hexdigest() != expected:
                raise ValueError('Changed after freeze: '+path)


def summaries(scores, human, indices, systems):
    values = np.asarray(scores, float)[indices][:, systems]
    reference = np.asarray(human, float)[indices][:, systems]
    if not len(indices) or np.any(~np.isfinite(values)) or np.any(~np.isfinite(reference)):
        return {'system_score_mae':None, 'tau_b':None, 'judge_means':None, 'human_means':None}
    a, b = values.mean(axis=0), reference.mean(axis=0)
    tau = float(kendalltau(a, b).statistic)
    return {'system_score_mae':float(np.abs(a-b).mean()),
            'tau_b':tau if np.isfinite(tau) else None,
            'judge_means':a.tolist(), 'human_means':b.tolist()}


def decision(baseline, proposed, interval, complete):
    if not complete or baseline is None or proposed is None or interval is None:
        return 'inconclusive'
    if baseline < .001:
        return 'uninformative'
    return 'met' if proposed <= .9*baseline and interval['upper_95'] < 0 else 'missed'


def paired_bootstrap(left, right, human, indices, systems, samples=1000, seed=2718):
    if len(indices) < 20:
        return None
    arrays = [np.asarray(x, float)[indices][:, systems] for x in [left, right, human]]
    if any(np.any(~np.isfinite(x)) for x in arrays):
        return None
    rng = np.random.default_rng(seed)
    differences = []
    for _ in range(samples):
        draw = rng.integers(0, len(indices), len(indices))
        a, b, h = [x[draw].mean(axis=0) for x in arrays]
        differences.append(float(np.abs(b-h).mean()-np.abs(a-h).mean()))
    low, high = np.quantile(differences, [.025, .975])
    return {'lower_95':float(low), 'upper_95':float(high), 'draws':samples,
            'seed':seed, 'differences':differences}


def saved_paper_replay():
    def means(path, field):
        groups = defaultdict(list)
        with path.open() as handle:
            for row in csv.DictReader(handle):
                if row['topic'] != 'average' and row['topic'] != 'all':
                    groups[row['runid']].append(float(row[field]))
        return {run:float(np.mean(values)) for run, values in groups.items()}, {run:len(values) for run, values in groups.items()}
    reference, ref_counts = means(LOCAL/'runs/dl19.ndcg_cut10', 'ndcg_cut_10')
    printed = {'original':.953,'binary':.869,'umbrela_zeroshot':.920,'exam_binary':.794,
               'exam_graded_max':.881,'exam_graded_mean':.863,'nuggets_all':.863,
               'nuggets_all_strict':.857,'nuggets_vital':.839,'nuggets_vital_strict':.836,
               'nuggets_weighted':.860,'nuggets_weighted_strict':.824,'preferences':.911}
    rows = []
    for path in sorted((LOCAL/'Compatibility/Output').glob('dl19.*.compatibility')):
        values, counts = means(path, 'compatibility')
        runs = sorted(set(values) & set(reference))
        value = float(kendalltau([reference[r] for r in runs], [values[r] for r in runs]).statistic)
        method = path.name.removeprefix('dl19.').removesuffix('.compatibility')
        rows.append({'method':method,'tau_b':value,'paper_printed':printed[method],
                     'matches_printed_precision':abs(value-printed[method]) <= .0005,
                     'joined_systems':len(runs),'topic_count_range':[min(counts.values()),max(counts.values())],
                     'reference_topic_count_range':[min(ref_counts.values()),max(ref_counts.values())]})
    if len(rows) != 13 or {row['method'] for row in rows} != set(printed):
        raise ValueError('Saved-score replay requires all 13 declared methods')
    return {'scope':'Saved per-topic score replay; no upstream metric code executed.', 'rows':rows}


def run():
    started = perf_counter()
    check_freeze()
    cases, provenance = load()
    names = [Path(p).name.removeprefix('input.').removesuffix('.txt') for p in provenance['system_paths']]
    human = [[ndcg(case['human'], order) for order in case['positions']] for case in cases]
    original = [[ndcg(case['base'], order) for order in case['positions']] for case in cases]
    eligible = [i for i, case in enumerate(cases) if ideal_dcg(case['human']) > 0]
    heldout = [i for i in eligible if cases[i]['split'] == 'heldout']
    diagnostic = [i for i in eligible if cases[i]['split'] == 'diagnostic']
    matrices, logs, unresolved = {}, {}, []
    for mode in MODES:
        matrices[mode], logs[mode] = {}, {}
        for method in METHODS:
            matrices[mode][method], logs[mode][method] = {}, {}
            for percent in PERCENTS:
                scores, audits = [], []
                for i, case in enumerate(cases):
                    a, b = case['base'], case['auxiliary'][mode]
                    difference = np.abs((a > 0).astype(float)-b) if mode == 'binary' else np.abs(a-b)
                    keys = select_keys(case['topic'], case['documents'], difference, case['exposure'], percent, method)
                    oracle = ReplayOracle(case['human'], budget_count(percent, len(a)))
                    corrected = repair(a, oracle, keys)
                    row = [ndcg(corrected, order) for order in case['positions']]
                    if i in heldout and any(value is None for value in row):
                        unresolved.append({'topic_index':i,'mode':mode,'method':method,'percent':percent,'reason':'zero judge IDCG'})
                    scores.append(row)
                    selection = sorted(case['documents'][k] for k in keys)
                    audits.append({'candidates':len(a),'requested':len(keys),
                                   'selection_sha256':hashlib.sha256(json.dumps(selection,separators=(',',':')).encode()).hexdigest(),
                                   'changed_grades':int(np.sum(corrected != a)),
                                   'reviewed_top_rank_exposure':float(case['exposure'][keys].sum())})
                matrices[mode][method][str(percent)] = scores
                logs[mode][method][str(percent)] = audits
    random, random_logs = {}, {}
    for seed in range(50):
        random[str(seed)], random_logs[str(seed)] = {}, {}
        for percent in PERCENTS:
            scores, audits = [], []
            for i, case in enumerate(cases):
                keys = select_keys(case['topic'], case['documents'], [], case['exposure'], percent, 'random', seed)
                oracle = ReplayOracle(case['human'], budget_count(percent, len(case['base'])))
                corrected = repair(case['base'], oracle, keys)
                row = [ndcg(corrected, order) for order in case['positions']]
                if i in heldout and any(value is None for value in row):
                    unresolved.append({'topic_index':i,'method':'random','seed':seed,'percent':percent,'reason':'zero judge IDCG'})
                scores.append(row)
                audits.append({'requested':len(keys),'selection_sha256':hashlib.sha256(json.dumps(sorted(case['documents'][k] for k in keys),separators=(',',':')).encode()).hexdigest()})
            random[str(seed)][str(percent)] = scores
            random_logs[str(seed)][str(percent)] = audits
    if any(original[i][s] is None for i in heldout for s in HELDOUT_SYSTEMS):
        unresolved.append({'method':'original','reason':'zero base IDCG'})
    reference = {'human':human,'original':original,'system_names':names,
                 'topic_keys':[f'Q{i+1:02}' for i in range(len(cases))],
                 'topic_splits':[case['split'] for case in cases],
                 'eligible_human_topic_indices':eligible,'primary_topic_indices':heldout,
                 'human_zero_idcg_indices':[i for i in range(len(cases)) if i not in eligible]}
    save(ROOT/'results/topic-scores.json', {'reference':reference,'audited':matrices,'random':random})
    save(ROOT/'results/audit-logs.json', {'policies':logs,'random':random_logs})
    cohorts = {'heldout':HELDOUT_SYSTEMS,'exposure':list(range(5)),'all':list(range(10))}
    curves = []
    for mode in MODES:
        for method in METHODS:
            for percent in PERCENTS:
                row = {'auxiliary':mode,'method':method,'percent':percent}
                row['cohorts'] = {name:summaries(matrices[mode][method][str(percent)], human, heldout, systems) for name,systems in cohorts.items()}
                row['diagnostic_heldout_systems'] = summaries(matrices[mode][method][str(percent)], human, diagnostic, HELDOUT_SYSTEMS)
                row['all_topics_heldout_systems'] = summaries(matrices[mode][method][str(percent)], human, eligible, HELDOUT_SYSTEMS)
                row['human_reviews'] = sum(logs[mode][method][str(percent)][i]['requested'] for i in heldout)
                row['candidate_pairs'] = sum(len(cases[i]['documents']) for i in heldout)
                curves.append(row)
    random_summary = []
    for percent in PERCENTS:
        values = [summaries(random[str(seed)][str(percent)], human, heldout, HELDOUT_SYSTEMS) for seed in range(50)]
        loss = [x['system_score_mae'] for x in values]
        random_summary.append({'percent':percent,'streams':50,
                               'mae_mean':float(np.mean(loss)) if all(v is not None for v in loss) else None,
                               'mae_10th':float(np.quantile(loss,.1)) if all(v is not None for v in loss) else None,
                               'mae_90th':float(np.quantile(loss,.9)) if all(v is not None for v in loss) else None,
                               'first_stream':values[0]})
    left, right = matrices['mean']['disagreement']['5'], matrices['mean']['proposed']['5']
    baseline = summaries(left,human,heldout,HELDOUT_SYSTEMS)['system_score_mae']
    proposed = summaries(right,human,heldout,HELDOUT_SYSTEMS)['system_score_mae']
    bootstrap = paired_bootstrap(left,right,human,heldout,HELDOUT_SYSTEMS)
    complete = len(heldout) >= 20 and not unresolved
    primary = {'comparator':'disagreement','proposed':'disagreement_times_exposure',
               'auxiliary':'released-record mean; not canonical Llama qrel','percent':5,
               'heldout_topics':len(heldout),'heldout_systems':5,'baseline_mae':baseline,'proposed_mae':proposed,
               'difference':None if baseline is None or proposed is None else proposed-baseline,
               'relative_reduction':None if baseline is None or baseline == 0 or proposed is None else 1-proposed/baseline,
               'status':decision(baseline,proposed,bootstrap,complete),
               'unresolved':unresolved,'bootstrap_95':None if bootstrap is None else {k:v for k,v in bootstrap.items() if k!='differences'}}
    if bootstrap is not None:save(ROOT/'results/bootstrap.json',bootstrap)
    # Source qids are replaced by stable study keys in public provenance.
    for contract in provenance['run_contracts']:
        for i, case in enumerate(cases):contract[f'Q{i+1:02}'] = contract.pop(case['topic'])
    save(ROOT/'derived/source-profile.json',provenance)
    summary = {'primary':primary,'curves':curves,'random':random_summary,
               'reference':reference,'original':summaries(original,human,heldout,HELDOUT_SYSTEMS),
               'budgets_percent':PERCENTS,'scope':'Retrospective label audit; no new judgments or retrieval runs.',
               'retrieval_system_outcome_scores_used_for_policy_selection':False,
               'runtime_seconds':perf_counter()-started}
    save(ROOT/'results/summary.json',summary)
    save(ROOT/'results/paper-score-replay.json',saved_paper_replay())
    print(json.dumps(primary,indent=2))


if __name__ == '__main__':
    run()
