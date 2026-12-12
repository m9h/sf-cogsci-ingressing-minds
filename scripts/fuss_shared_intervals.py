"""Measure repeated integration intervals without performing or replacing any solve."""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from inspect_fuss_pairs import REVISION, require

EVIDENCE = Path(__file__).resolve().parents[1] / 'docs/evidence'


def schedules(collector, ctx):
    """Encode each ordered solve as (start, stop, resets at start, final interval).

    All histories are for one model on the same sample grid. Solver settings
    are grouped separately by the caller. Token numbers are local to this run.
    """
    tokens = {}

    def encode(start, stop, assignments, final):
        return tokens.setdefault((start, stop, assignments, final), len(tokens) + 1)

    @lru_cache(None)
    def train(key):
        t = collector.ResetTrain(**json.loads(key))
        times = t.times().tolist()
        values = tuple((s, float(v).hex()) for s, v in sorted(t.values.items()))
        return (times[0], times[-1], values,
                [encode(a, b, values, False) for a, b in zip(times, times[1:])])

    def sequence(spec):
        data, values, start = [], (), 0.
        for t in spec['reset_trains']:
            if t['values']:
                first, last, assignments, internal = train(json.dumps(t, sort_keys=True))
                require(first > start, 'Expected strictly ordered, disjoint trains')
                data.append(encode(start, first, values, False))
                data.extend(internal)
                start, values = last, assignments
        stop = spec['stop']
        require(stop > start and ctx['grid'][np.searchsorted(ctx['grid'], stop)] == stop,
                'Unexpected endpoint')
        data.append(encode(start, stop, values, True))
        return np.asarray(data, dtype='>u4').tobytes()

    paths = {bid: sequence(spec) for bid, spec in ctx['inventory']['branches'].items()}
    return paths, {v: k for k, v in tokens.items()}


def common(left, right):
    n = min(len(left), len(right)) // 4
    diff = np.flatnonzero(np.frombuffer(left, dtype='>u4', count=n) !=
                          np.frombuffer(right, dtype='>u4', count=n))
    return int(diff[0]) if len(diff) else n


def read_trace(c, ctx, directories, task):
    saved = task['complete_array']
    path = directories[task['original_partition']] / saved['file']
    require(not path.is_symlink() and c.digest(path) == saved['sha256'], 'Changed trajectory')
    with np.load(path, allow_pickle=False) as z:
        times, values = z['times'], z['values']
        end = ctx['inventory']['branches'][task['branch_id']]['stop']
        require(list(z['observables']) == ctx['info']['observables'] and
                values.dtype == np.float64 and np.isfinite(values).all() and
                values.shape == (len(times), 12) and
                np.array_equal(times, ctx['grid'][ctx['grid'] <= end]), 'Wrong trace grid')
    return times, values


def measure(c, ctx, paths, tokens, indices, directories=None):
    """In lexicographic order the longest shared prefix is shared with the predecessor."""
    tasks = ctx['plan']['tasks']
    rows = sorted((paths[tasks[i]['branch_id']], i) for i in indices)
    require(len({tasks[i]['label'] for i in indices}) == 1, 'Mixed solver requests')
    previous = b''
    total = shared = pairs = changed = samples = cross = 0
    worst = 0.
    for data, i in rows:
        count = common(previous, data)
        total += len(data) // 4
        shared += count
        pairs += int(count > 0)
        if directories is not None:
            times, values = read_trace(c, ctx, directories, tasks[i])
            if count:
                _, end, _, final = tokens[int.from_bytes(data[4*count-4:4*count], 'big')]
                n = int(np.searchsorted(times, end, side='right' if final else 'left'))
                require(n > 0 and np.array_equal(times[:n], old_times[:n]), 'Different clocks')
                samples += n
                x, y = old_values[:n], values[:n]
                if not np.array_equal(x.view('uint64'), y.view('uint64')):
                    changed += 1
                    error = abs(x-y) / (c.ACCEPTANCE['atol'] + c.ACCEPTANCE['rtol'] *
                                        np.maximum(abs(x), abs(y)))
                    worst = max(worst, float(error.max()))
                cross += int(tasks[i]['original_partition'] != tasks[prior]['original_partition'])
            prior, old_times, old_values = i, times, values
        previous = data
    result = dict(requests=len(rows), segments=total, shared=shared, distinct=total-shared,
                  adjacent_pairs_sharing_intervals=pairs)
    if directories is not None:
        result.update(sample_vectors=samples, different_bits=changed, max_scaled_error=worst,
                      cross_partition_pairs=cross)
    return result


def main(args):
    repo = args.repo.resolve()
    require(subprocess.check_output(['git', '-C', repo, 'rev-parse', 'HEAD'], text=True).strip() == REVISION
            and not subprocess.check_output(['git', '-C', repo, 'status', '--porcelain']),
            'Use the pinned scheduling checkout')
    sys.path.insert(0, str(repo / 'python'))
    from scripts import collect_fuss_requests as c
    ctx = c.worker.context()
    c.worker.verify_source(ctx, REVISION)
    plan = ctx['plan']
    batch, = [v for v in c.read(EVIDENCE/'three-batches-20261212.json') if v['model'] == 'fuss']
    jobs = json.loads(batch['request']['inputs']['job_indices'])
    require(set(jobs) == set(map(int, batch['jobs'])) and batch['source_revision'] == REVISION
            and len(jobs) == 94, 'Unexpected follow-up jobs')
    submitted = set(plan['pilot_job_indices']) | set(jobs)
    pending = [i for job in plan['jobs'] if job['index'] not in submitted for i in job['tasks']]
    original = [t['index'] for t in plan['tasks'] if t['state'] == 'completed'
                and t['label'].startswith('scipy')]
    require(len(set(pending)) == len(pending) == 1705 and len(original) == 871 and
            all(plan['tasks'][i]['label'].startswith('scipy') for i in pending),
            'Unexpected Radau scope')
    folders = None
    if args.check_arrays:
        folders = {p['shard_index']: (args.originals / f"partition-{p['shard_index']}"
                   if args.originals else Path(p['directory'])) for p in ctx['parent']['partitions']}
    paths, tokens = schedules(c, ctx)
    result = dict(revision=REVISION, model_id=plan['experiment']['model_id'],
                  binding_sha256=c.worker.BINDING_SHA, acceptance=c.ACCEPTANCE,
                  submitted_runs=[46343854645, batch['run_id']], integrations_performed=0,
                  reused_integrations=0, restart_validated=False)
    for name, group in [('original', original), ('unscheduled', pending)]:
        result[name] = {}
        for label in ('scipy', 'scipy_refined'):
            ids = [i for i in group if plan['tasks'][i]['label'] == label]
            result[name][label] = measure(c, ctx, paths, tokens, ids,
                                          folders if name == 'original' else None)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path)
    parser.add_argument('--check-arrays', action='store_true', help='Compare the original 871 saved Radau arrays')
    parser.add_argument('--originals', type=Path, help='Parent directory of partition-0 through partition-31')
    print(json.dumps(main(parser.parse_args()), indent=2, sort_keys=True, allow_nan=False))
