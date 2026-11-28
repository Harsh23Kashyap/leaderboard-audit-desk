"""Independently recount derived scores and, when available, the local-only source replay."""
import hashlib
import json
import math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def require(test, message):
    if not test:
        raise AssertionError(message)


def close(a, b, message):
    require((a is None and b is None) or (a is not None and b is not None and abs(a-b) < 1e-9), message)


def mean(values):
    return math.fsum(values)/len(values)


def tau(left, right):
    concordant = discordant = tie_left = tie_right = 0
    for i in range(len(left)):
        for j in range(i):
            a, b = left[i]-left[j], right[i]-right[j]
            if a == 0 and b == 0:
                continue
            if a == 0:
                tie_left += 1
            elif b == 0:
                tie_right += 1
            elif a*b > 0:
                concordant += 1
            else:
                discordant += 1
    denominator = math.sqrt((concordant+discordant+tie_left)*(concordant+discordant+tie_right))
    return (concordant-discordant)/denominator if denominator else None


def aggregate(scores, human, topics, systems):
    if not topics or any(scores[i][s] is None or human[i][s] is None for i in topics for s in systems):
        return {'system_score_mae':None,'tau_b':None,'judge_means':None,'human_means':None}
    left = [mean([scores[i][s] for i in topics]) for s in systems]
    right = [mean([human[i][s] for i in topics]) for s in systems]
    return {'system_score_mae':mean([abs(a-b) for a,b in zip(left,right)]),
            'tau_b':tau(left,right),'judge_means':left,'human_means':right}


def verify_summary(expected, actual):
    for key in ['system_score_mae','tau_b']:
        close(expected[key],actual[key],key)
    for key in ['judge_means','human_means']:
        if expected[key] is None:
            require(actual[key] is None,key)
        else:
            for a,b in zip(expected[key],actual[key]):close(a,b,key)


def local_source_check(saved, logs):
    folder = ROOT/'data/local/upstream'
    if not folder.exists():
        return {'available':False,'scope':'Public numeric recount only; upstream qrels/runs are not redistributed.'}
    def judgments(name):
        result = {}
        for line in (folder/name).read_text().splitlines():
            q,_,d,g = line.split()
            result.setdefault((q,d),[]).append(int(g))
        return result
    h = judgments('data/qrels.dl19-passage.txt')
    a = judgments('raw qrels/gpt-4o/umbrela/umbrela_dl19.txt')
    b = judgments('raw qrels/llama3.2/umbrela/umbrella_llama3.2_dl19.txt')
    binary = judgments('raw qrels/llama3.2/binary/binary_llama3.2_dl19.txt')
    split = json.loads((ROOT/'data/local/topic-split.json').read_text())
    topics = split['diagnostic']+split['heldout']
    selection = json.loads((ROOT/'sources/acquisition-selection.json').read_text())
    paths = selection['exposure_systems']+selection['heldout_systems']
    runs = []
    for path in paths:
        by_topic = {q:[] for q in topics}
        for line in (folder/path).read_text().splitlines():
            q,_,d,rank,_,_ = line.split()
            if q in by_topic:by_topic[q].append((int(rank),d))
        runs.append({q:[d for _,d in sorted(rows)[:10]] for q,rows in by_topic.items()})
    common = set(h)&set(a)&set(b)
    checked = 0
    def evaluate(labels, order):
        ideal = math.fsum(g/math.log2(i+2) for i,g in enumerate(sorted(labels.values(),reverse=True)[:10]))
        return math.fsum(labels.get(d,0)/math.log2(i+2) for i,d in enumerate(order[:10]))/ideal if ideal else None
    for i,q in enumerate(topics):
        docs = sorted(d for qq,d in common if qq == q)
        base = {d:a[(q,d)][0] for d in docs}
        human = {d:h[(q,d)][0] for d in docs}
        exposure = {d:0. for d in docs}
        for run in runs[:5]:
            for rank,d in enumerate(run[q]):
                if d in exposure:exposure[d] += 1/(5*math.log2(rank+2))
        for s,run in enumerate(runs):
            close(evaluate(human,run[q]),saved['reference']['human'][i][s],'Human source score')
            close(evaluate(base,run[q]),saved['reference']['original'][i][s],'Base source score')
            checked += 2
        for mode, methods in saved['audited'].items():
            auxiliary = {d:mean(b[(q,d)]) if mode=='mean' else b[(q,d)][0] if mode=='first' else b[(q,d)][-1] if mode=='last' else binary[(q,d)][0] for d in docs}
            difference = {d:abs((int(base[d]>0) if mode=='binary' else base[d])-auxiliary[d]) for d in docs}
            for method,budgets in methods.items():
                for percent,values in budgets.items():
                    priority = {d:difference[d] if method=='disagreement' else exposure[d] if method=='exposure' else difference[d]*exposure[d] for d in docs}
                    order = sorted(docs,key=lambda d:(-priority[d],hashlib.sha256(f'clarke-audit-v1:{q}:{d}'.encode()).hexdigest()))
                    count = (int(percent)*len(docs)+99)//100
                    chosen = order[:count]
                    expected = logs['policies'][mode][method][percent][i]
                    require(expected['requested']==count,'Exact policy budget')
                    require(expected['selection_sha256']==hashlib.sha256(json.dumps(sorted(chosen),separators=(',',':')).encode()).hexdigest(),'Policy source selection')
                    corrected = dict(base)
                    corrected.update({d:human[d] for d in chosen})
                    for s,run in enumerate(runs):
                        close(evaluate(corrected,run[q]),values[i][s],'Corrected source score')
                        checked += 1
        for seed,budgets in saved['random'].items():
            ordered = sorted(docs,key=lambda d:hashlib.sha256(f'clarke-random-v1:{seed}:{q}:{d}'.encode()).hexdigest())
            for percent,values in budgets.items():
                count = (int(percent)*len(docs)+99)//100
                chosen = ordered[:count]
                expected = logs['random'][seed][percent][i]
                require(expected['requested']==count,'Random budget')
                require(expected['selection_sha256']==hashlib.sha256(json.dumps(sorted(chosen),separators=(',',':')).encode()).hexdigest(),'Random source selection')
                corrected = dict(base);corrected.update({d:human[d] for d in chosen})
                for s,run in enumerate(runs):
                    close(evaluate(corrected,run[q]),values[i][s],'Random source score');checked += 1
    return {'available':True,'independent_scalar_source_scores':checked,'selection_digests_recounted':True}


def require_complete_bootstrap(bootstrap):
    require(bootstrap.get('draws') == 1000, 'Expected 1000 bootstrap draws')
    require(bootstrap.get('seed') == 2718, 'Frozen bootstrap seed')
    require(len(bootstrap.get('differences', [])) == 1000, 'Truncated bootstrap artifact')


def validate():
    saved = json.loads((ROOT/'results/topic-scores.json').read_text())
    summary = json.loads((ROOT/'results/summary.json').read_text())
    logs = json.loads((ROOT/'results/audit-logs.json').read_text())
    reference = saved['reference'];topics = reference['primary_topic_indices'];human = reference['human'];systems = list(range(5,10))
    require(len(set(reference['topic_keys']))==43,'43 unique topic witnesses')
    require(sum(s=='heldout' for s in reference['topic_splits'])==30,'Held-out split')
    for ledger in ['protocol-before-score.sha256','code-before-score.sha256']:
        for line in (ROOT/ledger).read_text().splitlines():
            expected,name = line.split('  ',1);path = ROOT/name
            if name.startswith('data/local/') and not path.exists():continue
            require(path.exists() and hashlib.sha256(path.read_bytes()).hexdigest()==expected,'Frozen file: '+name)
    cohorts = {'heldout':systems,'exposure':list(range(5)),'all':list(range(10))}
    diagnostic = [i for i in reference['eligible_human_topic_indices'] if reference['topic_splits'][i]=='diagnostic']
    for curve in summary['curves']:
        values = saved['audited'][curve['auxiliary']][curve['method']][str(curve['percent'])]
        for name,cohort in cohorts.items():verify_summary(aggregate(values,human,topics,cohort),curve['cohorts'][name])
        verify_summary(aggregate(values,human,diagnostic,systems),curve['diagnostic_heldout_systems'])
        verify_summary(aggregate(values,human,reference['eligible_human_topic_indices'],systems),curve['all_topics_heldout_systems'])
        audit = logs['policies'][curve['auxiliary']][curve['method']][str(curve['percent'])]
        require(curve['human_reviews']==sum(audit[i]['requested'] for i in topics),'Public review denominator')
        require(all(row['requested']==(curve['percent']*row['candidates']+99)//100 for row in audit),'Public exact budget')
    require(set(saved['random']) == {str(i) for i in range(50)},'All 50 fixed random streams')
    for row in summary['random']:
        losses = [aggregate(saved['random'][str(i)][str(row['percent'])],human,topics,systems)['system_score_mae'] for i in range(50)]
        defined = all(value is not None for value in losses)
        close(mean(losses) if defined else None,row['mae_mean'],'Random mean')
        close(float(np.quantile(losses,.1)) if defined else None,row['mae_10th'],'Random 10th')
        close(float(np.quantile(losses,.9)) if defined else None,row['mae_90th'],'Random 90th')
        verify_summary(aggregate(saved['random']['0'][str(row['percent'])],human,topics,systems),row['first_stream'])
    left = saved['audited']['mean']['disagreement']['5'];right = saved['audited']['mean']['proposed']['5']
    baseline = aggregate(left,human,topics,systems)['system_score_mae'];proposed = aggregate(right,human,topics,systems)['system_score_mae']
    close(baseline,summary['primary']['baseline_mae'],'Primary baseline');close(proposed,summary['primary']['proposed_mae'],'Primary proposed')
    close(None if baseline is None or proposed is None else proposed-baseline,summary['primary']['difference'],'Primary difference')
    close(None if baseline is None or baseline == 0 or proposed is None else 1-proposed/baseline,summary['primary']['relative_reduction'],'Primary relative reduction')
    interval = None
    if (ROOT/'results/bootstrap.json').exists():
        bootstrap = json.loads((ROOT/'results/bootstrap.json').read_text());require_complete_bootstrap(bootstrap);rng = np.random.default_rng(2718);draws=[]
        for _ in range(1000):
            selected = [topics[int(i)] for i in rng.integers(0,len(topics),len(topics))]
            draws.append(aggregate(right,human,selected,systems)['system_score_mae']-aggregate(left,human,selected,systems)['system_score_mae'])
        for a,b in zip(draws,bootstrap['differences']):close(a,b,'Paired bootstrap scalar recount')
        interval = bootstrap['upper_95'];close(float(np.quantile(draws,.975)),interval,'Bootstrap upper endpoint');close(float(np.quantile(draws,.025)),bootstrap['lower_95'],'Bootstrap lower endpoint')
    complete = len(topics)>=20 and not summary['primary']['unresolved']
    expected = 'inconclusive' if not complete or baseline is None or proposed is None or interval is None else 'uninformative' if baseline<.001 else 'met' if proposed<=.9*baseline and interval<0 else 'missed'
    require(expected==summary['primary']['status'],'Primary verdict')
    local = local_source_check(saved,logs)
    report = {'status':'passed','public_curves_recounted':len(summary['curves']),
              'paired_bootstrap_draws_recounted':1000 if interval is not None else 0,
              'local_source_check':local,'raw_upstream_inputs_published':False}
    (ROOT/'results/validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':validate()
