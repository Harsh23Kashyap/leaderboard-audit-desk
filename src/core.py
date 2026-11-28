"""Audit selection sees released model records and exposure, never hidden human grades."""
import hashlib
from dataclasses import dataclass, field
import numpy as np

DISCOUNT = 1 / np.log2(np.arange(2, 12))


def digest(namespace, topic, document):
    return hashlib.sha256(f'{namespace}:{topic}:{document}'.encode()).hexdigest()


def budget_count(percent, pairs):
    if percent not in [0, 1, 2, 5, 10, 20] or pairs < 0:
        raise ValueError('Unsupported fixed budget')
    return min(pairs, (percent * pairs + 99) // 100)


def select_keys(topic, documents, disagreement, exposure, percent, method, seed=0):
    count = budget_count(percent, len(documents))
    if method == 'original':
        return []
    if method == 'disagreement':
        priority = disagreement
    elif method == 'exposure':
        priority = exposure
    elif method == 'proposed':
        priority = np.asarray(disagreement) * exposure
    elif method == 'random':
        return sorted(range(len(documents)), key=lambda i: digest(f'clarke-random-v1:{seed}', topic, documents[i]))[:count]
    else:
        raise ValueError('Unknown policy')
    if len(priority) != len(documents) or not np.all(np.isfinite(priority)):
        raise ValueError('Invalid audit features')
    return sorted(range(len(documents)), key=lambda i: (-float(priority[i]), digest('clarke-audit-v1', topic, documents[i])))[:count]


@dataclass
class ReplayOracle:
    labels: np.ndarray
    maximum: int
    requested: list = field(default_factory=list)

    def reveal(self, keys):
        if len(keys) != len(set(keys)) or set(keys) & set(self.requested):
            raise ValueError('Repeated audit key')
        if any(not isinstance(i, int) or i < 0 or i >= len(self.labels) for i in keys):
            raise ValueError('Unknown audit key')
        if len(self.requested) + len(keys) > self.maximum:
            raise ValueError('Audit budget exceeded')
        self.requested.extend(keys)
        return {i: int(self.labels[i]) for i in keys}


def repair(base, oracle, keys):
    corrected = np.asarray(base, dtype=float).copy()
    for i, grade in oracle.reveal(keys).items():
        corrected[i] = grade
    return corrected


def ideal_dcg(grades):
    values = np.asarray(grades, float)
    if np.any(~np.isfinite(values)) or np.any(values < 0):
        raise ValueError('Invalid grade')
    top = np.sort(values)[::-1][:10]
    return float(top @ DISCOUNT[:len(top)])


def ndcg(grades, positions):
    denominator = ideal_dcg(grades)
    if denominator <= 0:
        return None
    indices = np.asarray(positions[:10], int)
    if np.any(indices >= len(grades)) or np.any(indices < -1):
        raise ValueError('Invalid ranked index')
    gains = np.zeros(len(indices))
    known = indices >= 0
    gains[known] = np.asarray(grades)[indices[known]]
    return float((gains @ DISCOUNT[:len(gains)]) / denominator)


def score_error(scores, human, systems):
    scores = np.asarray(scores, float)[:, systems]
    human = np.asarray(human, float)[:, systems]
    if np.any(~np.isfinite(scores)) or np.any(~np.isfinite(human)):
        return None
    return float(np.mean(np.abs(scores.mean(axis=0) - human.mean(axis=0))))
