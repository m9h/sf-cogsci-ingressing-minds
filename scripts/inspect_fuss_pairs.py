"""Recheck all available Fuss trajectories, keeping missing requests explicit.

Reads the frozen GRN_ODE scheduling plan, original partition directories and a
verified collect_fuss_requests output. No integration or case recovery.
"""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import gzip
import json
from pathlib import Path
import subprocess
import sys

REVISION = '57cf4c983fb60d46cda18d4e3d2c9b2a49304e64'


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def checked(c, path, digest):
    require(not path.is_symlink() and c.digest(path) == digest, f'Changed file {path.name}')
    return c.read(path)


def original_paths(c, ctx, originals):
    result = {}
    for part in ctx['parent']['partitions']:
        index = part['shard_index']
        folder = (originals / f'partition-{index}' if originals else Path(part['directory']))
        report = checked(c, folder / 'report.json', part['report_sha256'])
        metadata = c.worker.partition_metadata(ctx['plan'], ctx['inventory'], index)
        require(report['metadata'] == metadata, 'Unexpected partition')
        result[index] = folder, metadata
    return result


def new_paths(c, ctx, collection, summary):
    data = checked(c, collection, summary['collection_sha256'])
    require(data['source_proof'] == c.worker.verify_source(ctx, REVISION)
            and data['binding_sha256'] == c.worker.BINDING_SHA
            and data['selection_sha256'] == summary['selection_sha256']
            and not data['verification_errors'] and not data['missing_artifacts'],
            'Unverified collection')
    jobs = {j['job_index']: j for j in summary['verified_jobs']}
    require(len(jobs) == len(data['jobs']) == len(summary['verified_jobs']), 'Duplicate job')
    tasks, interrupted = {}, set()
    for job in data['jobs']:
        index = job['job_index']
        require(all(job[k] == v for k, v in jobs.pop(index).items()), 'Job differs')
        planned = ctx['plan']['jobs'][index]['tasks']
        require(sorted(t['index'] for t in job['tasks']) == sorted(planned), 'Job scope differs')
        for row in job['tasks']:
            i = row['index']
            require(i not in tasks and i not in interrupted and ctx['plan']['tasks'][i]['state'] != 'completed',
                    'Duplicate or already completed task')
            if row['status'] == 'interrupted':
                require(job['job_conclusion'] == 'failure' and 'trace' not in row
                        and 'unclaimed_array_sha256' not in row, 'Unexpected interrupted output')
                interrupted.add(i)
                continue
            require(row['status'] == 'completed', 'Incomplete task')
            folder = collection.parent / 'evidence' / f"artifact-{job['artifact_id']}" / 'tasks' / str(i)
            tasks[i] = row, folder
    counts = dict(completed=len(tasks))
    if interrupted:
        counts['interrupted'] = len(interrupted)
    require(counts == data['new_task_states'] == summary['new_task_states'], 'Task status totals differ')
    require(len(tasks) == summary['combined_complete_arrays'] - 1785, 'Missing collected task')
    return tasks


def load_branch(c, ctx, bid, requests, sources, new):
    spec = ctx['inventory']['branches'][bid]
    info, grid = ctx['info'], ctx['grid']
    folder, meta = sources[requests[0]['original_partition']]
    require(bid in meta['selected_branch_ids'] and [t['label'] for t in requests] == c.worker.LABELS,
            'Unexpected branch or request order')
    experiment = meta['experiment']
    prior, traces, identities = None, {}, {}
    for task in requests:
        label, i = task['label'], task['index']
        if task['state'] == 'completed':
            prior = prior or checked(c, folder / (bid+'.json'), task['source_record_sha256'])
            require(prior['record_id'] == bid and prior['specification'] == spec and
                    prior['fingerprint'] == meta['fingerprint'], 'Original branch differs')
            outcome, saved = prior['integrations'][label], prior['traces'][label]
            require(saved == task['complete_array'] and
                    (label.startswith('scipy') or outcome['native_engine'] == 'copasi'),
                    'Original trace or engine differs')
            traces[label] = c.worker.load_saved(
                folder / saved['file'], saved, grid[grid <= spec['stop']], info['observables'],
                outcome, label, experiment['requests'][label],
                [c.ResetTrain(**t) for t in spec['reset_trains']], info['sha256'])
        elif i in new:
            row, path = new[i]
            checked(c, path / 'task.json', row['report_sha256'])
            record, traces[label] = c.worker.verify_task(
                task, spec, dict(experiment, fingerprint=meta['fingerprint']),
                grid, info, path, terminal_job=True)
            saved = record['trace']
            require(record['status'] == 'completed' and saved == row['trace'], 'Changed task')
        else:
            continue
        identities[label] = saved['sha256']
    return traces, identities, prior


def previous_results(ctx, new, summary):
    """Only reuse a published comparison for exactly the same immutable inputs."""
    from check_fuss_log import ROOT, check
    previous = json.loads((ROOT / 'fuss-pairs-20261212.json').read_bytes())
    source = json.loads((ROOT / 'fuss-followup34-20261212.json').read_bytes())
    raw = gzip.decompress((ROOT / 'fuss-pairs-20261212.jsonl.gz').read_bytes())
    require(sha256(raw).hexdigest() == 'd382fb9923a832fe3e1cb8256a50b44553e83641dc50a5030013ac1bf7fd7dba',
            'Unexpected starting log')
    check(previous, raw)
    require(previous['collection_sha256'] == source['collection_sha256']
            and previous['revision'] == summary['source_revision'] == REVISION
            and previous['binding_sha256'] == summary['binding_sha256'] == source['binding_sha256']
            and previous['requests'] == ctx['plan']['experiment']['requests']
            and previous['acceptance'] == ctx['plan']['experiment']['acceptance'],
            'Reference settings changed')
    require(all(j in summary['verified_jobs'] for j in source['verified_jobs']),
            'Previously verified jobs missing or changed')
    rows = [json.loads(line) for line in raw.splitlines()]
    expected = defaultdict(dict)
    for task in ctx['plan']['tasks']:
        if task['state'] == 'completed':
            saved = task['complete_array']
        elif task['index'] in new:
            saved = new[task['index']][0]['trace']
        else:
            continue
        expected[task['branch_id']][task['label']] = saved['sha256']
    return unchanged_rows(rows, expected, ctx['inventory']['branches'])


def unchanged_rows(rows, expected, branches):
    require({r['branch_id'] for r in rows} == set(branches) and len(rows) == len(branches),
            'Different branch inventory')
    reuse = {}
    for row in rows:
        bid = row['branch_id']
        current = expected.get(bid, {})
        require(row['traces'].items() <= current.items(), 'Missing or changed trace')
        if current == row['traces']:
            reuse[bid] = row
    return reuse


def evaluate(c, ctx, sources, new, summary, details, reuse=None):
    labels = c.worker.LABELS
    require(ctx['plan']['experiment']['acceptance'] == c.ACCEPTANCE, 'Tolerance changed')
    requests = defaultdict(list)
    for task in ctx['plan']['tasks']:
        requests[task['branch_id']].append(task)
    require(len(requests) == 1309, 'Unexpected branch scope')
    status, coverage, comparisons, worst = Counter(), Counter(), defaultdict(Counter), {}
    old_checks, verified, mismatches = 0, 0, []
    reused_pairs = 0
    with details.open('x') as output:
        for n, (bid, tasks) in enumerate(requests.items()):
            cached = reuse.get(bid) if reuse is not None else None
            if cached is None:
                traces, hashes, prior = load_branch(c, ctx, bid, tasks, sources, new)
            else:
                hashes, prior = cached['traces'], None
            verified += len(hashes)
            coverage[str(len(hashes))] += 1
            checks = {}
            for a, b in combinations((k for k in labels if k in hashes), 2):
                pair = a+'_vs_'+b
                if cached is not None:
                    result = cached['comparisons'][pair]
                    reused_pairs += 1
                else:
                    result = c.comparison(traces[a], traces[b], **c.ACCEPTANCE)
                if prior and pair in prior['comparisons']:
                    require(result == prior['comparisons'][pair], 'Original comparison differs')
                    old_checks += 1
                comparisons[pair]['pass' if result['passed'] else 'fail'] += 1
                checks[pair] = result
                if pair not in worst or result['max_scaled_error'] > worst[pair]['max_scaled_error']:
                    worst[pair] = dict(branch_id=bid, **{k: result[k] for k in
                        ('max_scaled_error', 'worst_observable', 'worst_time')})
            failures = [pair for pair, row in checks.items() if not row['passed']]
            if failures:
                mismatches.append(dict(branch_id=bid, pairs=failures))
            group = 'full' if len(checks) == 6 else 'partial' if checks else 'no_pair'
            status[group + ('_mismatch' if failures else '_agreement' if checks else '')] += 1
            output.write(json.dumps(dict(branch_id=bid, traces=hashes, comparisons=checks,
                                         missing=[k for k in labels if k not in hashes]),
                                    sort_keys=True, allow_nan=False)+'\n')
            if n % 100 == 0:
                print(n+1, verified, flush=True, file=sys.stderr)
    total = sum(sum(row.values()) for row in comparisons.values())
    require(verified == 1785 + len(new) == summary['combined_complete_arrays'] and
            total == sum(count * int(k) * (int(k)-1)//2 for k, count in coverage.items()),
            'Incomplete available comparisons')
    provenance = {} if reuse is None else dict(
        prior_log='fuss-pairs-20261212.jsonl.gz', carried_forward_pairs=reused_pairs,
        recomputed_pairs=total-reused_pairs, recomputed_histories=len(requests)-len(reuse))
    return dict(revision=REVISION, model_id=ctx['plan']['experiment']['model_id'], **provenance,
                binding_sha256=c.worker.BINDING_SHA, collection_sha256=summary['collection_sha256'],
                source_producer=c.worker.PRODUCER, acceptance=c.ACCEPTANCE, requests=ctx['plan']['experiment']['requests'],
                required_arrays=5236, verified_arrays=verified, unavailable_arrays=5236-verified,
                original_arrays=1785, additional_arrays=len(new), required_branches=len(requests),
                available_arrays_per_branch=coverage, branch_status=status, comparisons=comparisons,
                total_pairs=total, original_comparisons_reproduced=old_checks,
                worst_scaled_error_by_pair=worst, disagreements=mismatches,
                comparison_log_sha256=c.digest(details), numerical_integrations_performed=0,
                recovered_cases_claimed=False, whole_model_pass_claimed=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path)
    parser.add_argument('collection', type=Path)
    parser.add_argument('verification', type=Path)
    parser.add_argument('details', type=Path)
    parser.add_argument('--originals', type=Path, help='Directory containing partition-0 through partition-31')
    parser.add_argument('--reuse-dec12', action='store_true',
                        help='Use the first December 12 log only for histories with identical trace hashes')
    args = parser.parse_args()
    repo = args.repo.resolve()
    require(subprocess.check_output(['git','-C',repo,'rev-parse','HEAD'], text=True).strip() == REVISION
            and not subprocess.check_output(['git','-C',repo,'status','--porcelain']), 'Use pinned checkout')
    sys.path.insert(0, str(repo / 'python'))
    from scripts import collect_fuss_requests as collector
    ctx = collector.worker.context()
    summary = collector.read(args.verification)
    new = new_paths(collector, ctx, args.collection, summary)
    paths = original_paths(collector, ctx, args.originals)
    reuse = previous_results(ctx, new, summary) if args.reuse_dec12 else None
    result = evaluate(collector, ctx, paths, new, summary, args.details, reuse)
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
