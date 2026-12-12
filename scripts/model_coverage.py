"""Rebuild the 35-model table from fixed GRN_ODE Git objects and two hub audits.

No solver runs or network access. Use a full GRN_ODE clone containing both
revisions. Run with --check to compare the checked-in files byte for byte.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
RESULTS = "4e5ebcb2362f969f1006144e102adaee483a1f87"
BREAKING = "f45fed315f63c19f66690dffe676caf1681fe011"


def retention(score):
    """Independently evaluate the release-window criterion from saved means."""
    m = score['means']
    train, reference, baseline = m['train'], m['train_control'], m['baseline']
    shift = train - reference
    relaxed = m['relax'] - m['relax_control']
    limit = 2 * (1e-7 + 2e-5 * max(abs(train), abs(reference)))
    up = train > max(reference, baseline) and train >= 2 * max(reference, baseline)
    down = train < min(reference, baseline) and train <= min(reference, baseline) / 2
    assert score['response_direction'] == int(up) - int(down)
    assert score['training_effect_resolved'] == (abs(shift) > limit)
    if abs(shift) <= limit:
        return None
    return (up and relaxed >= shift / 2) or (down and relaxed <= shift / 2)


def build(repo):
    sources = {}

    def git_file(rev, path):
        key = rev + ":" + path
        data = subprocess.check_output(["git", "-C", str(repo), "show", key])
        sources[key] = hashlib.sha256(data).hexdigest()
        return data

    def report(name, rev=RESULTS):
        return json.loads(git_file(rev, "python/results/" + name + ".json"))

    def hub(name):
        path = "docs/evidence/" + name + ".json"
        data = (ROOT / path).read_bytes()
        sources[path] = hashlib.sha256(data).hexdigest()
        return json.loads(data)

    def by_network(data):
        records = {m['network']: m for m in data['models']}
        assert len(data['models']) == 35 and set(records) == set(range(1, 36))
        return records

    baseline, single, repeated, paired, jax = [
        by_network(report(name + '/report')) for name in
        ('catalog', 'catalog-memory', 'catalog-repeated', 'catalog-paired', 'catalog-jax')]
    audit = report('catalog-paired/audit')
    original = by_network(audit)
    breaking = by_network(report('catalog-breaking-celliere29-20261116/coverage-index', BREAKING))
    tyson = hub('tyson-full-inventory-audit-20261126')
    ueda = hub('ueda-complete-model-20261121')['combined_model_audit']
    francois, = report('catalog-paired-francois-full-recovery/audit')['models']
    recoveries = {
        30: report('catalog-paired-marhl-case-recovery/report'),
        32: report('catalog-paired-scipy-vilar-cases/audit'),
        35: report('catalog-paired-scipy-rohwer-cases/audit'),
    }
    records = []
    for n in range(1, 36):
        b, s, rep, p, j, orig, br = [group[n] for group in
                                    (baseline, single, repeated, paired, jax, original, breaking)]
        model = b['biomodel_id']
        assert all(row['biomodel_id'] == model for row in (s, rep, p, j, orig, br))
        xml = git_file(RESULTS, 'python/models/' + model + '.xml')
        assert hashlib.sha256(xml).hexdigest() == b['sha256'] == j['model_sha256'] == s['model_sha256']
        assert b['status'] == 'passed' and b['comparison']['passed']
        assert b['comparison']['samples'] == 5001 and len(b['engines']) == 2
        assert s['status'] == rep['status'] == 'passed'
        assert len(s['cases']) == s['passed_cases'] == s['expected_cases'] == s['evaluated_cases']
        assert rep['passed_cases'] == rep['evaluated_cases'] == rep['expected_cases'] == s['passed_cases']
        labels = Counter()
        uncertain_inputs = zero_cases = zero_responses = 0
        for case in s['cases'].values():
            assert case['status'] == 'passed' and case['comparison']['passed']
            left, right = [case['scores'][label] for label in s['engines']]
            assert set(left) == set(right)
            if case['degenerate_zero_baseline']:
                zero_cases += 1
                zero_responses += len(left)
                assert case['level'] == 0
            uncertain_inputs += bool(case['unresolved_responses'])
            for key, score in left.items():
                label = score['matched_retention']
                assert retention(score) is label is retention(right[key]) is right[key]['matched_retention']
                if case['degenerate_zero_baseline']:
                    assert label is None
                assert (label is None) == (key in case['unresolved_responses'])
                labels[label] += 1
        assert p['evaluated_cases'] == p['expected_cases'] == orig['cases']
        assert p['passed_cases'] == orig['passed_cases']
        failed = {f['case'] for f in audit['failed_cases'] if f['network'] == n}
        assert len(failed) + p['passed_cases'] == p['expected_cases']
        unresolved = sorted(failed)
        if n == 25:
            assert francois['network'] == n and francois['biomodel_id'] == model
            assert francois['passed_cases'] == francois['cases'] == p['expected_cases']
            unresolved = []
        elif n in recoveries:
            result = recoveries[n]
            assert result['model_id'] == model and result['model_sha256'] == b['sha256']
            assert set(result['cases']) == failed
            unresolved = sorted(k for k, v in result['cases'].items() if v['status'] != 'passed')
            assert p['expected_cases'] - len(unresolved) == result['combined_passed_cases']
        else:
            assert not failed
        # A later whole-model result supersedes its historical inventory only
        # when the evidence contains the entire original case count.
        passing = br['has_passing_complete_model_audit']
        complete = br['has_terminal_complete_initial_inventory']
        if n == 5:
            assert tyson['cases'] == br['expected_cases'] and tyson['complete_case_coverage']
            assert tyson['passed_cases'] + len(tyson['failed_cases']) == tyson['cases']
            complete, passing = True, tyson['all_numerical_validations_passed']
        if n == 11:
            assert ueda['network'] == n and ueda['model_id'] == model
            assert ueda['expected_cases'] == ueda['combined_passed_cases'] == br['expected_cases']
            assert ueda['complete_conditional_search'] and ueda['complete_initial_case_coverage']
            passing = ueda['whole_model_validation_passed']
        assert complete and br['no_eligible_cases'] == (br['expected_cases'] == 0)
        assert j['status'] in ('unsupported', 'passed')
        records.append(dict(network=n, biomodel_id=model, name=b['name'], sbml_sha256=b['sha256'],
                            baseline_engines=b['engines'], baseline_max_scaled_error=b['comparison']['max_scaled_error'],
                            observables=len(b['observables']), single_passed=s['passed_cases'],
                            repeated_passed=rep['passed_cases'], single_retained=labels[True],
                            single_not_retained=labels[False], single_unresolved=labels[None],
                            single_inputs_with_unresolved=uncertain_inputs, zero_inputs=zero_cases,
                            zero_input_responses=zero_responses,
                            paired_total=p['expected_cases'], paired_original_passed=p['passed_cases'],
                            paired_passed=p['expected_cases']-len(unresolved), paired_unresolved=unresolved,
                            intervention_initial_cases=br['expected_cases'], intervention_inventory_complete=complete,
                            intervention_audit_passed=passing, jax=j['status'], jax_limit=j.get('reason')))
    assert len({m['biomodel_id'] for m in records}) == 35
    assert [row['network'] for row in records if row['single_retained'] == 0] == [17]
    assert records[16]['zero_inputs'] == records[16]['single_passed'] == 16
    assert records[16]['zero_input_responses'] == records[16]['single_unresolved'] == 112
    assert [row['network'] for row in records if row['paired_unresolved']] == [32]
    assert [row['network'] for row in records if row['jax'] == 'unsupported'] == [1, 6, 14]
    totals = {key: sum(m[key] for m in records) for key in (
        'observables', 'single_passed', 'repeated_passed', 'single_retained', 'single_not_retained',
        'single_unresolved', 'single_inputs_with_unresolved', 'zero_inputs', 'zero_input_responses', 'paired_total', 'paired_original_passed',
        'paired_passed', 'intervention_initial_cases', 'intervention_inventory_complete', 'intervention_audit_passed')}
    totals.update(baseline_passed=len(records), jax_passed=sum(m['jax']=='passed' for m in records),
                  zero_candidate_models=[m['network'] for m in records if not m['intervention_initial_cases']])
    return dict(revisions=dict(reports=RESULTS, intervention_inventory=BREAKING),
                input_sha256=sources, totals=totals, models=records)


def main():
    if not __debug__:
        raise RuntimeError("Run without Python optimization to retain integrity checks")
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("repository", type=Path)
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    data = build(args.repository)
    print(data['totals'])
    outputs = {"docs/evidence/model-coverage.json": json.dumps(data, indent=2, ensure_ascii=False) + "\n",
               "docs/model-coverage.md": render(data)}
    for name, text in outputs.items():
        path = ROOT / name
        if args.check:
            assert path.read_bytes() == text.encode(), f"Stale output: {name}"
        else:
            path.write_bytes(text.encode())


def render(data):
    t = data['totals']
    models = data['models']
    paired_models = [m for m in models if m['paired_total']]
    paired_passed = sum(m['paired_passed'] == m['paired_total'] for m in paired_models)
    npositive = sum(row['single_retained'] > 0 for row in models)
    assessed = sum(t[k] for k in ('single_retained', 'single_not_retained', 'single_unresolved'))
    zero = len(t['zero_candidate_models'])
    lines = [f"""# What the 35 models actually show

**{npositive} of {len(models)} models** have at least one response that meets the matched
retention rule in our single-input screen. In the remaining model, Cao's toggle
switch (17), all 16 input cases had a zero baseline for the stimulated variable. Multiplication by the stimulus
factor left zero unchanged. All 112 response assessments were unresolved.
This experiment cannot tell us whether that switch can retain a different input.

## What counts as retention?

We compare a stimulated simulation with an untreated simulation at the same
times. The training effect is the difference between their mean responses
during stimulation. The release effect is the corresponding difference after
stimulation stops. The screen requires a twofold increase or decrease relative
to both baseline and untreated means, with at least half of that shift from
the untreated value still present after release.

A training effect whose magnitude is at or below twice the mixed numerical
tolerance is unresolved. Specifically, if the stimulated and untreated
training means are $S$ and $C$, this happens when
$|S-C| \\leq 2(10^{{-7}} + 2 \\times 10^{{-5}} \\max(|S|, |C|))$.

A retained response can reflect a persistent concentration change or a shift in
the phase of an oscillation. This screen alone cannot establish associative
learning. The [plots and sham control](outputs.md) illustrate why.

| Result across {assessed:,} response assessments | Count |
|---|---:|
| Met the matched retention criterion | {t['single_retained']:,} |
| Resolved, did not meet the criterion | {t['single_not_retained']:,} |
| Training effect too small to classify | {t['single_unresolved']:,} |

A single input can affect many measured responses. Of {t['single_passed']} input cases,
{t['single_inputs_with_unresolved']} have at least one unresolved response. The {t['zero_inputs']} zero-baseline cases
account for {t['zero_input_responses']} of those unresolved assessments. The observations share models,
inputs and parameters and should not be treated as independent samples of biology.

## Coverage by model

All {t['baseline_passed']} untreated baselines passed independent comparisons across {t['observables']}
observable series. Model 14 uses two delay-equation solvers. The other 34 use
RoadRunner and COPASI. A JAX check is separate and covers {t['jax_passed']} models.

**Inputs** counts cases passing each of the single-input and repeated-input
screens. **Responses** lists retained / resolved without retention / unresolved
in the single-input screen. **Paired** lists numerical passes / cases after
recovery. **Intervention** gives the numerical audit outcome and the number of
initial cases. An open audit can reflect a persistent disagreement, missing
controls, or both. Model links point to the exact SBML files used.

| # | Model and SBML | Inputs | Responses | Paired | Intervention | JAX |
|---:|---|---:|---:|---:|---|---|"""]
    for row in models:
        mid = row['biomodel_id']
        title = ' '.join(row['name'].replace('_', ' ').split())
        link = f"https://github.com/m9h/GRN_ODE/blob/{RESULTS}/python/models/{mid}.xml"
        paired_score = f"{row['paired_passed']}/{row['paired_total']}" if row['paired_total'] else "No cases"
        status = 'Pass' if row['intervention_audit_passed'] else 'Open'
        count = row['intervention_initial_cases']
        intervention = f"{status} ({count:,})" if count else "No candidates"
        jax = 'Pass' if row['jax'] == 'passed' else 'Unsupported'
        lines.append(f"| {row['network']} | [{title}]({link}) | {row['single_passed']} | "
                     f"{row['single_retained']} / {row['single_not_retained']} / {row['single_unresolved']} | "
                     f"{paired_score} | {intervention} | {jax} |")
    vilar = models[31]['paired_unresolved']
    names = ', '.join(f"`{k}`" for k in vilar)
    lines.append(f"""
## How to interpret the gaps

- The intervention inventory contains {t['intervention_initial_cases']:,} initial cases. The published
  {t['intervention_audit_passed']}/35 passing audits include {zero} models with no eligible initial cases.
  Among the {len(models)-zero} models with candidates, {t['intervention_audit_passed']-zero} pass the complete audit.
  Neither fraction measures how often a memory was disrupted.
- Paired stimulation originally passed {t['paired_original_passed']:,} of {t['paired_total']:,} cases. The
  François, Marhl, Vilar and Rohwer reports bring this to {t['paired_passed']:,}.
  Only {len(paired_models)} models contributed paired cases, and {paired_passed} of them passed all their
  paired comparisons. The three
  unresolved Vilar pairs are {names}. The suffixes `up` and `down` specify stimulus directions.
- In the JAX implementation tested here, model 1 requires SBML events, model 6
  uses rules outside the supported subset and model 14 requires delayed state.
  All three have passing independent baseline comparisons.
- Goldbeter model 3 has two mathematical inputs that drive fractions above one.
  See the [model-domain discussion](https://github.com/m9h/GRN_ODE/blob/{RESULTS}/python/CATALOG_BREAKING.md#a-domain-limit-exposed-by-the-goldbeter-model)
  before drawing biological conclusions.

## Reproduce this summary

From the reading-group hub, point the [builder](../scripts/model_coverage.py)
at a full clone of [GRN_ODE](https://github.com/m9h/GRN_ODE).

```sh
python3 scripts/model_coverage.py ../GRN_ODE --check
```

The script uses Git and the Python standard library. It verifies the model
identities, recomputes retention labels from both engines' saved means and
reconciles the [original intervention inventory](https://github.com/m9h/GRN_ODE/blob/{BREAKING}/python/results/catalog-breaking-celliere29-20261116/coverage-index.json)
with the [Tyson](evidence/tyson-full-inventory-audit-20261126.json) and
[Ueda](evidence/ueda-complete-model-20261121.json) audits. The
[machine-readable table](evidence/model-coverage.json) includes source hashes.
The check uses archived results without repeating any integrations. For
simulation details, see the [protocol](https://github.com/m9h/GRN_ODE/blob/{RESULTS}/python/CATALOG_MEMORY.md)
and [current validation work](kinetics-validation.md).
""")
    return '\n'.join(lines)


if __name__ == '__main__':
    main()
