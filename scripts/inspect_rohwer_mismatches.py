"""Independently check every four-trace disagreement in a Rohwer inventory.

Run with an incremental summary and the corresponding partition collection.
The tolerance is the original symmetric absolute plus relative criterion.
No integrations are performed. Trajectories and job evidence remain unchanged.
"""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import argparse
import json
import numpy as np


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def inspect_branch(branch, evidence):
    key = branch['record_id']
    details = branch['independent_audit']
    arrays = {}
    for label in ['roadrunner', 'roadrunner_refined', 'scipy', 'scipy_refined']:
        trace = details['traces'][label]
        assert trace['file'] == f'{key}-{label}.npz'
        path = evidence / key / trace['file']
        assert digest(path) == trace['sha256']
        with np.load(path, allow_pickle=False) as raw:
            if arrays:
                assert np.array_equal(raw['times'], times) and list(raw['observables']) == names
            else:
                times = raw['times']
                names = list(raw['observables'])
            values = raw['values']
            assert values.shape == (len(times), len(names)) == (branch['sample_count'], 17)
            assert np.isfinite(values).all()
            arrays[label] = values
    failures = {}
    assert len(details['comparisons']) == 6
    for first, second in combinations(arrays, 2):
        name = first + '_vs_' + second
        x, y = arrays[first], arrays[second]
        scaled = abs(x-y) / (1e-7 + 2e-5 * np.maximum(abs(x), abs(y)))
        recorded = details['comparisons'][name]
        i, j = np.unravel_index(scaled.argmax(), scaled.shape)
        assert float(scaled[i, j]) == recorded['max_scaled_error']
        assert float(times[i]) == recorded['worst_time'] and names[j] == recorded['worst_observable']
        assert bool(scaled[i, j] <= 1) == recorded['passed']
        if not recorded['passed']:
            failures[name] = dict(max_scaled_error=float(scaled[i,j]), worst_time=float(times[i]),
                                  observable=str(names[j]), sample_times_above_threshold=int(np.any(scaled > 1, axis=1).sum()))
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('summary', type=Path)
    parser.add_argument('collection', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Run with Python assertions enabled')
    summary = json.loads(args.summary.read_bytes())
    expected = {row['record_id']: row['failed'] for row in summary['mismatches']}
    assert len(expected) == summary['terminal_status']['mismatch']
    results = {}
    for item in summary['partitions']:
        path = args.collection / f"partition-{item['index']}.json"
        assert digest(path) == item['result_sha256']
        partition = json.loads(path.read_bytes())
        assert partition['archive_sha256'] == item['archive_sha256']
        for branch in partition['branches']:
            if branch['status'] != 'mismatch':
                continue
            key = branch['record_id']
            assert key not in results and branch['complete_diagnostic'] and branch['verified_arrays'] == 4
            evidence = args.collection / str(partition['run_id']) / 'attempt-1' / f"artifact-{item['artifact_id']}" / 'evidence'
            results[key] = inspect_branch(branch, evidence)
            assert sorted(results[key]) == sorted(expected[key]) and results[key]
    assert set(results) == set(expected)
    frequencies = Counter(name for result in results.values() for name in result)
    first = 'roadrunner_vs_roadrunner_refined'
    refined = 'roadrunner_refined_vs_scipy_refined'
    report = dict(input_sha256=digest(args.summary), auditor_sha256=digest(Path(__file__)),
                  mismatched_branches=len(results), trajectory_files=4*len(results),
                  independent_comparisons=6*len(results), failures_by_pair=dict(frequencies),
                  only_roadrunner_refinement_failed=sum(set(row) == {first} for row in results.values()),
                  refined_pair_agrees=len(results)-frequencies[refined],
                  max_scaled_error=max((v['max_scaled_error'] for d in results.values() for v in d.values()),default=0),
                  new_integrations=0, cases_recovered=0)
    print(json.dumps(report))
    with args.output.open('x') as out:
        json.dump(dict(report, failures=results), out, indent=2)
        out.write('\n')


if __name__ == '__main__':
    main()
