"""Compare the fresh 475-history raw replay with inputs to the 74-case decision replay."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from replay_ciliberto import EVIDENCE, REVISION, read, require


def compare(early, replay):
    index_path = early / 'branch-index.json'
    audit_path = early / 'audit.json'
    index = read(index_path)
    audit = read(audit_path)
    published = read(EVIDENCE / 'ciliberto-replay-20261216.json')
    summary = read(replay / 'summary.json')
    require(summary == published and summary['revision'] == REVISION and
            sha256((replay / 'cases.json').read_bytes()).hexdigest() == summary['case_scores_sha256'],
            'Case replay changed')
    require(audit['model_id'] == summary['model_id'] and not audit['verification_errors']
            and audit['complete_branch_outcomes'] == 475 and audit['verified_arrays'] == 1900
            and audit['numerical_integrations_performed'] == 0 and len(index) == 7334,
            'Incorrect scope for early-stage replay')
    counts = Counter()
    for bid, meta in index.items():
        if not meta['complete_diagnostic']:
            continue
        require(len(bid) == 64 and set(bid) <= set('0123456789abcdef')
                and meta['file'] == bid + '.json', 'Invalid branch file')
        branch = read(early / 'branches' / meta['file'], meta['sha256'])
        saved = read(replay / 'branches' / meta['file'])
        require(branch['record_id'] == saved['record_id'] == bid and
                branch['verified_arrays'] == saved['verified_arrays'] == 4 and
                branch['status'] == saved['status'] == meta['status'] and
                branch['complete_diagnostic'] and saved['complete_diagnostic'] and
                branch['windows'] == saved['windows'], 'Original window or classification changed')
        counts[branch['stage'], branch['status']] += 1
    require(counts == {('published','confirmed'):215, ('diagnostics','confirmed'):257,
                       ('diagnostics','mismatch'):3}, 'Rechecked stage totals differ')
    return dict(new_integrations=0, original_arrays_rechecked=1900, original_histories_rechecked=475,
                original_confirmed=472, original_mismatches=3,
                early_replay_windows_and_statuses_identical=True,
                branch_index_sha256=sha256(index_path.read_bytes()).hexdigest(),
                report_sha256=sha256(audit_path.read_bytes()).hexdigest(),
                input_validation_sha256=sha256((early/'input-validation.json').read_bytes()).hexdigest(),
                raw_reaudit_includes_later_controls=False, source_revision=REVISION,
                audit_script_sha256=audit['audit_script_sha256'], model_id=audit['model_id'],
                scope_sha256=audit['scope_sha256'], case_scores_sha256=summary['case_scores_sha256'],
                numerical_errors=[])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('early', type=Path)
    parser.add_argument('replay', type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.early, args.replay), indent=2))
