"""Recompute the first Fuss intervention from four trajectories per history."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys

from inspect_fuss_pairs import REVISION, load_branch, new_paths, original_paths, require

CASE = 'srco__up--srci__up'


def score(ctx, collection, summary, originals):
    from scripts import collect_fuss_requests as c
    from grn_memory.breaking_scores import classification_key, remaining_responses, trial_scores
    from grn_memory.catalog_breaking import trial_windows
    from grn_memory.catalog_repeated import summarize
    from grn_memory.scipy_breaking_recovery import common_eligibility

    new = new_paths(c, ctx, collection, summary)
    paths = original_paths(c, ctx, originals)
    inv = ctx['inventory']
    case = inv['cases'][CASE]
    plan = case['original_plan']
    roles = case['potential_trials']['first']['branches']
    labels = c.worker.LABELS
    source = common_eligibility(plan, labels)
    responses = list(plan['responses'])
    histories = dict(roles, baseline=inv['full_untreated_control'])
    require(len(set(histories.values())) == len(histories) == 9, 'Incomplete controls')
    cells, evidence = {}, {}
    for role, bid in histories.items():
        requests = [t for t in ctx['plan']['tasks'] if t['branch_id'] == bid]
        traces, hashes, _ = load_branch(c, ctx, bid, requests, paths, new)
        require(set(hashes) == set(traces) == set(labels), 'Four complete trajectories required')
        checks = {a+'_vs_'+b: c.comparison(traces[a], traces[b], **c.ACCEPTANCE)
                  for a, b in combinations(labels, 2)}
        require(len(checks) == 6 and all(row['passed'] for row in checks.values()),
                'Trajectory disagreement')
        evidence[role] = dict(branch_id=bid, traces=hashes,
                              max_scaled_error={k: v['max_scaled_error'] for k, v in checks.items()})
        if role != 'baseline':
            k = round((inv['branches'][bid]['stop'] - 1010) / 400)
            cells[role] = dict(windows={label: summarize(t, trial_windows(k))
                                        for label, t in traces.items()})
    scores = {label: trial_scores(cells, label, responses, source, 1) for label in labels}
    keys = {label: {r: classification_key(scores[label][r]) for r in responses} for label in labels}
    disagree = [r for r in responses if any(keys[e][r] != keys[labels[0]][r] for e in labels)]
    remaining = {a+'_vs_'+b: remaining_responses(scores, responses, (a, b))
                 for a, b in (labels[::2], labels[1::2])}
    return dict(case=CASE, trial='first', revision=REVISION, model_id=ctx['plan']['experiment']['model_id'],
                collection_sha256=summary['collection_sha256'], acceptance=c.ACCEPTANCE,
                baseline_and_controls=evidence, scores=scores, classifications=keys,
                controlled_disagreements=disagree, remaining_responses=remaining,
                whole_case_pass_claimed=False, whole_model_pass_claimed=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repo', type=Path)
    parser.add_argument('collection', type=Path)
    parser.add_argument('verification', type=Path)
    parser.add_argument('--originals', type=Path)
    args = parser.parse_args()
    repo = args.repo.resolve()
    require(subprocess.check_output(['git','rev-parse','HEAD'], cwd=repo, text=True).strip() == REVISION
            and not subprocess.check_output(['git','status','--porcelain'], cwd=repo), 'Use pinned checkout')
    sys.path.insert(0, str(repo / 'python'))
    from scripts import collect_fuss_requests as collector
    result = score(collector.worker.context(), args.collection, collector.read(args.verification), args.originals)
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
