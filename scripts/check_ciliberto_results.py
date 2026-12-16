"""Check the saved Ciliberto scores and trial paths without loading simulation software."""
from collections import Counter
import gzip
from hashlib import sha256
import json

from replay_ciliberto import EVIDENCE, LABELS, read, require


def check_results():
    summary = read(EVIDENCE/'ciliberto-replay-20261216.json')
    later = read(EVIDENCE/'ciliberto-256-union-20261216.json', summary['union_sha256'])
    early = read(EVIDENCE/'ciliberto-first-complete-20261121.json')
    require(early['status_sha256'] == summary['diagnostic_status_sha256'], 'Changed early evidence')
    disputed = {r['record_id'] for r in early['branches'] if r['status']=='mismatch'}
    disputed.update(r['record_id'] for r in later['mismatches'])
    require(len(disputed)==4 and summary['statuses']=={'confirmed':7330,'mismatch':4}, 'Wrong status')
    failed = sum(len(r['failed_comparisons']) for r in early['branches']) + later['failed_comparisons']
    require(failed == summary['failed_pairs'] == 8 and summary['checked_pairs']==7334*6,
            'Incomplete pair counts')
    def archived(key, digest_key):
        data = gzip.decompress((EVIDENCE/f'ciliberto-{key}-20261216.json.gz').read_bytes())
        require(sha256(data).hexdigest() == summary[digest_key], 'Changed '+key)
        return json.loads(data)
    cases = archived('cases', 'case_scores_sha256')
    conflicts = archived('conflicts', 'conflicts_sha256')
    decisions = read(EVIDENCE/'ciliberto-decisions-20261216.json')
    require(set(cases)==set(summary['case_results'])==set(decisions) and len(cases)==74
            and not summary['whole_model_pass_claimed'] and not summary['original_passing_cases_included']
            and summary['baseline_passed'] and len(conflicts)==summary['original_passing_histories_to_revalidate'],
            'Unexpected scope')
    passes, observed = 0, set()
    counts = Counter()
    for name, case in cases.items():
        require(all(case[k]==v for k,v in summary['case_results'][name].items()), 'Case summary differs')
        controls = set(case['required_potential_branches'])
        bad = controls & disputed
        observed.update(bad)
        info = decisions[name]
        require(sorted(bad)==info['disputed_potential_histories'] and
                case['all_original_and_potential_controls_confirmed'] == (not bad), 'Wrong control assignment')
        paths = {}
        for kind in ('primary','refined'):
            search = case[kind+'_search']
            trials = search['trials']
            counts[kind] += len(trials)
            used = set()
            paths[kind] = {}
            for trial, record in trials.items():
                ids = set(record['branches'].values())
                require(len(ids)==8 and ids<=controls and set(record['scores'])==set(LABELS)
                        and all(set(values)==set(record['responses']) for values in record['scores'].values()),
                        'Missing trial controls or scores')
                require(not record['controlled_classification_disagreements']
                        and not record['raw_reversal_disagreements'] and not record['missing_score_engines']
                        and record['passed']==(not ids & disputed), 'Unexpected trial result')
                used.update(ids)
                paths[kind][trial] = {k:record[k] for k in ('breakers','responses')}
            require(search['complete_conditional_search'] and not search['unresolved_conditional_decisions']
                    and sorted(used)==search['used_branches'] and search['passed']==(not used & disputed)
                    and info[kind]==dict(trials=len(trials),passed=search['passed'],
                        disputed_histories_used=sorted(used & disputed),controlled_disagreements={},raw_disagreements={})
                    and case[kind+'_matches_original_path']==(paths[kind]==case['original_path']),
                    'Inconsistent search')
        require(paths['primary']==paths['refined'] and case['conditional_paths_agree'] and
                case['baseline_passed'] and case['passed']==(not bad), 'Invalid case outcome')
        passes += case['passed']
    require(observed==disputed and passes==summary['cases_passing']==72 and
            counts=={'primary':1770,'refined':1770}, 'Invalid combined outcome')
    return passes, len(cases), counts['primary']


if __name__ == '__main__':
    passed, total, count = check_results()
    print(f'{passed}/{total} selected cases pass. Verified {count} trials at each setting.')
