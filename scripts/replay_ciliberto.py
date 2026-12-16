"""Replay all 74 Ciliberto cases from independently audited trajectory windows.

Supply the pinned GRN_ODE checkout, validated input bundle, original 215-branch
audit, first-stage collection/status.json, and a directory of numbered later
partition reports. Use a new output directory. No integrations are performed.
"""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys

REVISION = '4e5ebcb2362f969f1006144e102adaee483a1f87'
PUBLISHED_INDEX = '2889f1808ac421d0a1052b91efd622473e72408743b95dfd7c67640ce5219a5e'
EVIDENCE = Path(__file__).resolve().parents[1] / 'docs/evidence'
LABELS = ('roadrunner', 'roadrunner_refined', 'scipy', 'scipy_refined')
PAIRS = {a+'_vs_'+b for a, b in combinations(LABELS, 2)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path, expected=None):
    raw = path.read_bytes()
    require(not path.is_symlink() and (expected is None or sha256(raw).hexdigest() == expected),
            'Input digest or file type differs for '+path.name)
    return json.loads(raw)


def check(row, bid):
    require(row['record_id'] == bid and set(row['windows']) == set(row['traces']) == set(LABELS)
            and set(row['comparisons']) == PAIRS, 'Missing trajectory evidence')
    for pair in row['comparisons'].values():
        m = pair['max_scaled_error']
        require(pair['observables'] == len(pair['per_observable_max_scaled_error']) == 20
                and 0 <= m == max(pair['per_observable_max_scaled_error'].values())
                and pair['passed'] is (m <= 1), 'Inconsistent comparison')
    passed = all(r['passed'] for r in row['comparisons'].values())
    require(row['status'] == ('confirmed' if passed else 'mismatch'), 'Inconsistent status')


def verified_rows(published, diagnostics, controls, later):
    index = read(published/'branch-index.json', PUBLISHED_INDEX)
    for bid, meta in index.items():
        if 'file' in meta:
            require(meta['file'] == bid+'.json', 'Unexpected saved audit location')
            yield 'published', None, bid, read(published/'branches'/meta['file'], meta['sha256'])
    first = read(EVIDENCE/'ciliberto-first-complete-20261121.json')
    status = read(diagnostics, first['status_sha256'])
    for part in status['partitions']:
        for branch in part['branches']:
            row, = branch['independent_audit']['branches']
            yield 'diagnostics', part['index'], branch['record_id'], row
    require(sorted(x['index'] for x in later['partitions']) == list(range(256)),
            'Missing or repeated control partition')
    for part in later['partitions']:
        i = part['index']
        report = read(controls/f'{i}.json', part['audit_sha256'])
        if i == 43:
            require(report['row']['previous']['index'] == i, 'Wrong recovered partition')
            report = dict(report['result'], index=report['row']['index'])
        require(report['index'] == i and report['complete_selected_diagnostics']
                and sum(b['status']=='confirmed' for b in report['branches']) == part['confirmed'], 'Wrong control partition')
        bad = {r['record_id']:r['failed_pairs'] for r in later['mismatches'] if r['index']==i}
        require({b['record_id'] for b in report['branches'] if b['status']=='mismatch'} == set(bad),
                'Missing or unexpected control disagreement')
        for branch in report['branches']:
            comparisons = branch['independent_audit']['comparisons']
            require({k:v for k,v in comparisons.items() if not v['passed']} == bad.get(branch['record_id'], {}),
                    'Control comparison results differ')
            require(branch['complete_diagnostic'] and branch['verified_arrays'] == 4,
                    'Incomplete control')
            yield 'controls', i, branch['record_id'], branch['independent_audit']


def main(repo, bundle, published, diagnostics, controls, output):
    require(subprocess.check_output(['git','rev-parse','HEAD'], cwd=repo, text=True).strip() == REVISION
            and not subprocess.check_output(['git','status','--porcelain'], cwd=repo), 'Use pinned checkout')
    sys.path.insert(0, str(repo/'python'))
    from scripts import audit_ciliberto_full_cases as full
    context, first = full.load_context()
    _, inventory, _, _, _ = context
    scope = full.scope(context, first)
    later = read(EVIDENCE/'ciliberto-256-union-20261216.json')
    require(later['source'] == REVISION and later['model_id'] == scope['model_id'], 'Source changed')
    full.producer.inputs.validate(bundle, full.producer.MANIFEST_SHA)
    output.mkdir()
    (output/'branches').mkdir()
    store = full.BranchStore(output/'branches', inventory)
    counts = Counter()
    failures = 0
    for stage, i, bid, row in verified_rows(published, diagnostics, controls, later):
        slot = scope['branches'][bid]
        require(slot['stage'] == stage and slot['partition'] == i, 'Wrong branch assignment')
        check(row, bid)
        failures += sum(not v['passed'] for v in row['comparisons'].values())
        store.add(bid, dict(record_id=bid, status=row['status'], windows=row['windows'],
                            complete_diagnostic=True, verified_arrays=4))
        counts[stage] += 1
    require(counts == {'published':215, 'diagnostics':260, 'controls':6859}
            and all(e['complete_diagnostic'] for e in store.index.values()), 'Incomplete replay')
    reference = read(full.ROOT/'results/catalog-repeated'/(inventory['model_id']+'.json'))
    config = read(full.producer.inputs.ORIGINAL/'shard-0'/(inventory['model_id']+'.json'))['configuration']
    baseline, cases = full.replay(inventory, store, read(bundle/'original-cases.json'), reference, config)
    require(len(cases)==74, 'Incomplete case list')
    conflicts = full.discrepancies(bundle, store)
    full.write(output/'cases.json', cases)
    full.write(output/'conflicts.json', conflicts)
    outcomes = {name:{k:r[k] for k in ('passed', 'conditional_paths_agree',
                'primary_matches_original_path','refined_matches_original_path',
                'all_original_and_potential_controls_confirmed')} for name, r in cases.items()}
    summary = dict(revision=REVISION, model_id=inventory['model_id'], stage_counts=counts,
        statuses=Counter(s['status'] for s in store.index.values()), failed_pairs=failures,
        checked_pairs=6*len(store), verified_trajectories=4*len(store), baseline_passed=baseline,
        cases_replayed=len(cases), cases_passing=sum(r['passed'] for r in cases.values()),
        search_paths_differ=sum(not r['conditional_paths_agree'] for r in cases.values()),
        original_passing_histories_to_revalidate=len(conflicts), case_results=outcomes,
        case_scores_sha256=full.digest(output/'cases.json'), conflicts_sha256=full.digest(output/'conflicts.json'),
        published_index_sha256=PUBLISHED_INDEX, diagnostic_status_sha256=full.digest(diagnostics),
        union_sha256=full.digest(EVIDENCE/'ciliberto-256-union-20261216.json'),
        numerical_integrations_performed=0, original_passing_cases_included=False,
        whole_model_pass_claimed=False)
    full.write(output/'summary.json', summary)
    print(summary['statuses'],summary['cases_passing'],summary['search_paths_differ'],len(conflicts))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('repo','bundle','published','diagnostics','controls','output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    main(*(p.resolve() for p in vars(args).values()))
