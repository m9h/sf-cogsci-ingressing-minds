# What the kinetics project demonstrates

For a side-by-side [35-model comparison](model-coverage.md), see the per-model
table and its reproducible scoring script. For plots and current cloud outputs, see
[Where are the computational outputs?](outputs.md).
The [15 December meeting review](meeting-2026-12-15.md) selects the finished
examples for discussion. The dated execution accounts below preserve historical
observations; [12 December's job check](evidence/meeting-cloud-status-20261212.json)
confirms the Fuss pilot, Ciliberto 65-audit batch and three Marhl continuations
have all ended. Their [verified outputs and subsequent runs](outputs.md#what-the-current-cloud-work-produces)
are summarized in the output guide. The following accounts describe individual
stages of the work at the dates indicated.

## Two ways to measure the effect of an intervention

In the [Marhl calcium model](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000039.xml),
we lowered CaM and then lowered CaPr. We measured cytosolic calcium
(`Ca_cyt`) when the cue was presented again. The [first trial and all four
scores](evidence/marhl-coverage-20261216.json) illustrate two different questions.

* **Did the response reverse?** The mean went from 0.004341 before the cue
  to 0.004215 during it. The [MATLAB-style rule](https://github.com/m9h/GRN_ODE/blob/b1d75528fc4eb5b8a1fee2e6c57ea4323d8a8be5/python/grn_memory/breaking_scores.py)
  required a fall to two thirds of the earlier value or less. The search continued.
* **How much did prior stimulation still matter?** For each history we
  subtracted the matched sham response from the cue response. We then
  compared previously stimulated and unstimulated systems. That difference
  was 0.156275 without the CaPr intervention and 0.000162 with it. The
  intervention reduced the measured history effect by about 99.9%. A small
  positive effect remained above numerical resolution.

Both results can hold at once. The first question compares two time windows
in a single trajectory. The second needs eight trajectories to separate
the cue, earlier stimulation and the intervention. Neither result alone
establishes that the network learned or forgot something.

The [16 December archive check](evidence/marhl-archives-20261216.json)
covered 1,320 original and parent archives. The [case replay](https://github.com/m9h/GRN_ODE/blob/b1d75528fc4eb5b8a1fee2e6c57ea4323d8a8be5/python/grn_memory/marhl_cases.py)
used heyoka and mpmath at 128 and 192 bits. Both implement Taylor methods.
Each of the 119 complete histories passed all six comparisons across the
full time grid. No earlier passing measurement window contradicted those
results. One of twelve cases met every requirement in that first audit.
The [follow-up](evidence/marhl-continuations-20261216.json) added a second
passing case, bringing the total to 120 complete histories and 720 passing
comparisons. The subsequent replay below completed a third case.

## Checking a control that the search did not use

For **CaER down, CaM down**, both precision settings stopped after the
first trial. One required control was still missing. It was the sham
for a possible third trial with CaPr raised, in the arm with the
intervention alone. This does not mean that the network reached that
trial. The [case inventory](outputs.md#why-a-complete-trajectory-can-leave-a-case-open)
counts all possible paths, including the ones the search did not take.

Two restart attempts stopped while requesting the original job list.
The [revised lookup](https://github.com/m9h/GRN_ODE/tree/63b97601c2c4b1deb031da277f770481651b8479/python/results/marhl-direct-20261216)
retrieved the exact job and archive by ID. The original Linux worker
validated the saved state before computing the remaining 2,992 samples.
We [checked the arrays independently](evidence/marhl-direct-20261217.json).
All 218,009 earlier samples were preserved byte for byte. All four stored
trajectories matched at every one of the 221,001 times for five variables.
The comparison concerns the saved floating-point values. Internal
high-precision solver states can differ.

To repeat the [raw check](../scripts/check_marhl_restart.py), use the full
collection produced by the linked procedure, including its parent archives.
From the hub root with NumPy installed, run

```sh
hash=$(python3 -c 'import json; print(json.load(open("docs/evidence/marhl-direct-20261217.json"))["collection_sha256"])')
python3 -B scripts/check_marhl_restart.py /path/to/full-audit/collection "$hash"
```

## Checking the next 46 outputs

The [18 December comparison](evidence/marhl-46-20261218.json) preserves
all 974 previously verified trajectories. Ten continuations finished and
preserved every earlier observation across 2,002,048 sample times. Of
[36 calculations started from scratch](https://github.com/m9h/GRN_ODE/actions/runs/49986174703),
32 finished and four saved checkpoints. The 42 additions completed 26
histories. Each history requires two Taylor implementations at two precisions.
All 156 additional pairwise comparisons passed. Three of the twelve selected
cases have passed so far.

The [two cases still open at that point](outputs.md#why-a-complete-trajectory-can-leave-a-case-open)
show why reporting a percentage of completed trajectories can be misleading.
In one case, an unavailable sham belongs to an alternative path through the
protocol. In the other, unavailable controls prevent the calculation of two
third-trial scores on the actual path. We keep both cases open under the same
rule. The four restarts below supplied those missing controls.

To reproduce the comparison, use the archived full audits from 17 and 18
December, each with its collection of payloads. The [inventory](https://github.com/m9h/GRN_ODE/blob/63b97601c2c4b1deb031da277f770481651b8479/python/results/catalog-breaking-marhl-full-controls-20261118/inventory.json)
maps the possible trials to their controls. From the hub with NumPy installed,
run the [checker](../scripts/check_marhl_batch.py) and compare its output.

```sh
python3 -B scripts/check_marhl_batch.py "$PREVIOUS_AUDIT" "$CURRENT_AUDIT" \
  docs/evidence/marhl-direct-20261217.json "$INVENTORY" > /tmp/marhl-replay.json
cmp /tmp/marhl-replay.json docs/evidence/marhl-46-20261218.json
```

## Checking the four restarts

The [four completed jobs](https://github.com/m9h/GRN_ODE/actions/runs/50326940887)
preserved all 772,500 previously saved samples byte for byte and supplied
111,504 more. Each sample records five variables. Each completed trajectory
finished a different history, adding 24 pairwise comparisons. All passed.
The [new audit](evidence/marhl-four-20261218.json) covers all 1,520 task
assignments and preserves the earlier 1,016 complete trajectories.

The [two Pr interventions](outputs.md#does-the-calcium-response-reset) now
pass both searches. Lowering Pr ended the search at the first trial.
Raising Pr led to a second trial and four alternatives for the third.
The search path follows the original reversal rule. The comparison with
sham controls answers a separate question about prior stimulation.

Use the same inventory as above. Set `PREVIOUS_AUDIT` to the full audit
with 1,016 verified trajectories and `CURRENT_AUDIT` to the one with 1,020.
The JSON summaries alone do not contain the archived arrays.

```sh
python3 -B scripts/check_marhl_batch.py "$PREVIOUS_AUDIT" "$CURRENT_AUDIT" \
  docs/evidence/marhl-46-20261218.json "$INVENTORY" > /tmp/marhl-four.json
cmp /tmp/marhl-four.json docs/evidence/marhl-four-20261218.json
```

## Where Ciliberto trajectories disagree

**All 4,680 comparisons of window means passed. Seven comparisons of the
same trajectories failed at individual sample times.** The [case map and
diagnostic replay](evidence/ciliberto-case-map-20261212.json) cover all
three disagreements in the [original 260 diagnostics](evidence/ciliberto-first-complete-20261121.json).
Each history has 221,001 samples for 20 observables. We checked all six pairs
of four trajectories, using RoadRunner and SciPy Radau at two settings each.

| Third-trial history | Where the solvers differ | Sample times outside tolerance | Largest error divided by tolerance |
|---|---|---:|---:|
| Xic down, with cue | The two Radau settings disagree on Kin_a | 3, from 2204.04 through 2204.06 | 1.017 |
| Xic down, sham | The two Radau settings disagree on Kin_a | 4, from 2203.96 through 2203.99 | 1.037 |
| Deg_a down, sham | Five pairs disagree on Deg_a. The two Radau settings agree with each other. | 69–77 per failing pair, within 2026.21–2026.97 | 9.053 |

The first two rows both belong to the case starting with Xic_PCdk2_CycE up
and Deg_a up. The last belongs to Kin_a down and Xic_PCdk2_CycErem down.
These are possible third trials. Whether a particular search takes that
path depends on earlier responses. The [case auditor](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/scripts/audit_scipy_breaking_cases.py#L89-L101)
requires all possible controls to agree. Both cases therefore retain a
numerical failure under the current evidence.

For a second check, we compared the sample means for each of 13 windows
and 20 variables, across all six pairs and three histories. The worst
difference was **1.88% of the allowed difference**. A short excursion
can have little influence on a window mean. The comparison uses
`1e-7 + 2e-5 × max(|a|, |b|)` for both individual samples and means.
We left the full trajectory criterion unchanged. The replay did not
recompute case classifications or identify which integrator is more accurate.

### The 74 Ciliberto cases after all controls arrived

On 16 December we replayed every selected case. **72 of 74 passed the
original acceptance criteria.** The two remaining cases failed at the
trajectory level. All 1,770 trial evaluations at each setting had consistent
controlled classifications across the four trajectories. A label can stay
the same when the underlying time series disagree.

| Stage | Histories | Histories within tolerance | Passing pairwise comparisons |
|---|---:|---:|---:|
| Previously verified | 215 | 215 | 1,290 / 1,290 |
| First diagnostics | 260 | 257 | 1,553 / 1,560 |
| [All later controls](evidence/ciliberto-256-union-20261216.json) | 6,859 | 6,858 | 41,153 / 41,154 |
| **Total** | **7,334** | **7,330** | **43,996 / 44,004** |

As a separate check, we [reloaded the 1,900 original trajectories](evidence/ciliberto-early-reaudit-20261216.json)
behind the first 475 histories. All 475 classifications and sets of window
statistics matched the replay inputs, including the three original
disagreements. The remaining 6,859 histories use the independently computed
cloud audits, whose report hashes and partition assignments we checked locally.

The four trajectories per history come from two solvers at two settings,
giving 29,336 trajectories. The baseline passed. The two searches followed
the same path for every case. In 72 cases that path also matched the original
record. The two original records with `Kin_a` and `PCdk2_CycE` increased
in opposite intervention orders had stopped at the first decision. The new
evidence allowed each search to complete 24 trials.

The [additional discrepancy in partition 237](evidence/ciliberto-237-windows-20261216.json)
concerns a possible third trial in the first case above. A refined RoadRunner
trajectory and standard Radau trajectory for `Wee1_a` differed by 1.0097 times
the tolerance at model time 2195.75. All 1,560 comparisons of window means
passed. The search did not visit this sham control. The original criterion
requires every possible control, so the record remains in the count. The
three earlier disputed histories were used in both searches.

The [case summary](evidence/ciliberto-replay-20261216.json) and
[decision paths](evidence/ciliberto-decisions-20261216.json) show which cases
failed. This replay covers the 74 previously unsuccessful cases. The
[window comparison with original passing histories](evidence/ciliberto-conflicts-20261216.json.gz)
flagged no conflicting summaries. It did not repeat every originally passing
case or compare full trajectories across experimental runs. The model
therefore remains open.

### Check the 74-case replay

The [saved trial scores](evidence/ciliberto-cases-20261216.json.gz) include
both searches. From the hub root, use the standard library to verify their
digests, the original and replayed paths and the links between failed
trajectories and cases.

```sh
python3 -B scripts/check_ciliberto_results.py
```

To recompute scores from the numerical audits, use the pinned checkout below
and its dependencies. [The replay script](../scripts/replay_ciliberto.py)
uses the [original input bundle](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-ciliberto-full-controls-20261118),
the published 215-history audit directory, the original diagnostic collector's
`status.json` and 256 partition audits named `0.json` through `255.json`.
Partition 43 retains the recovery wrapper. These large inputs are separate
from the hub. The script verifies the stored report hashes, matches controls
to the frozen experiment, and invokes the original conditional search and
scoring functions on the audited windows. Use a new output directory.

```sh
../GRN_ODE/python/.venv/bin/python -B scripts/replay_ciliberto.py ../GRN_ODE \
  "$BUNDLE" "$PUBLISHED" "$DIAGNOSTICS/status.json" "$CONTROLS" case-replay
```

To check the first 475 histories directly from the original arrays, use
the pinned checkout's `python/scripts/audit_ciliberto_full_cases.py audit`
command with the same input bundle. Supply only the published and diagnostic
sources and set the later controls to `null` in its source descriptor.
That restricted audit should return 475 complete histories and zero
verification errors. It leaves the full inventory incomplete by design.
Compare its output with the decision replay from the hub root.

```sh
python3 -B scripts/check_ciliberto_early.py early-audit case-replay
```

The [comparison script](../scripts/check_ciliberto_early.py) requires exact
agreement on the status and every window statistic for each history.

### Reproduce the Ciliberto check

Use a clean [GRN_ODE checkout](https://github.com/m9h/GRN_ODE/tree/4e5ebcb2362f969f1006144e102adaee483a1f87)
at revision `4e5ebcb2362f969f1006144e102adaee483a1f87` with its Python
dependencies. From the hub, point the [replay script](../scripts/ciliberto_cases.py)
at a directory containing the original ZIPs from [run 44407336593](https://github.com/m9h/GRN_ODE/actions/runs/44407336593).
The expected filenames are `artifact-14520871978.zip`, `artifact-14564125376.zip`
and `artifact-14569556549.zip`. The raw ZIPs are retained separately from
the hub. GitHub downloads depend on artifact retention.

```sh
../GRN_ODE/python/.venv/bin/python -B scripts/ciliberto_cases.py ../GRN_ODE /path/to/archives
```

The script verifies archive and array hashes, observation grids and solver
settings. It reads the twelve disputed-history arrays and uses existing
audit reports for the other histories.

## Where the Rohwer solvers disagree

We verified [208 additional original archives](evidence/rohwer-original208-verification-20261212.json)
and rechecked the bytes of all 303 previously audited originals. [The new
results](evidence/rohwer-original208-audit-20261212.json) add 5,740 complete trajectories.
Each experimental history calls for two RoadRunner runs and two SciPy Radau
runs, one of each with tighter solver settings. Four complete trajectories give
six pairwise comparisons across the original time grid and all 17 observables.

| Outcome in the 208 new archives | Experimental histories |
|---|---:|
| All six comparisons pass | 1,212 |
| All four trajectories available, at least one comparison fails | 64 |
| Final failure recorded with a missing trajectory | 38 |
| Interrupted before a final outcome | 207 |
| Never started | 2,867 |

We [independently rechecked the mismatches](evidence/rohwer-original208-mismatches-20261212.json)
from 256 original trajectory files. In 59 of the 64 histories, the two
RoadRunner runs differed beyond tolerance. In 29 histories this was the only
failed comparison. The two Radau runs agreed in all 64. When we compared
the refined RoadRunner and Radau runs, they agreed in 35 and disagreed in 29.
A refined pair agreeing does not erase a failure under the original six-way
criterion. These checks identify sensitivity to numerical settings. They do
not establish which trajectory is closer to the exact solution.

The [recheck script](../scripts/inspect_rohwer_mismatches.py) uses the original
criterion $|x-y| \leq 10^{-7} + 2 \times 10^{-5} \max(|x|,|y|)$ at each sample.
To repeat the check with the retained collection and NumPy, run this command
from the hub root.

```sh
python scripts/inspect_rohwer_mismatches.py \
  docs/evidence/rohwer-original208-audit-20261212.json \
  /path/to/rohwer/collection mismatch-recheck.json
```

The large collection is stored outside this repository. The original
[producer and audit definitions](https://github.com/m9h/GRN_ODE/tree/988d39156ee4eb758f9a788d8b84c1e235143a39/python/results/catalog-breaking-rohwer-later-controls-20261118)
describe how to generate it. Combined with earlier results, the incremental
inventory now covers 16,303 trajectories and 3,746 diagnostic outcomes. Of 11,674 required
branches, 7,928 still lack an outcome. The denominator includes 750
first-stage branches and 10,924 later controls.

The [breakdown by stage](evidence/rohwer-stage-coverage-20261212.json)
shows what remains. Among the 7,928 open histories, 7,333 had never started,
594 were interrupted, and one in partition 337 had no checkpoint. They
contain 1,549 complete trajectories and still lack 30,163 of the requested
trajectories. This count excludes finished runs that recorded a numerical
failure.

The [combined auditor](https://github.com/m9h/GRN_ODE/blob/988d39156ee4eb758f9a788d8b84c1e235143a39/python/scripts/audit_rohwer_generation_cases.py)
finished checking the retained evidence. All 11,674 history identifiers,
outcomes and trajectory counts matched the incremental inventory. Of
3,746 terminal outcomes, 3,424 agreed, 162 had a numerical mismatch, and
160 ended without every trajectory. No verification errors were reported.

The [123-case coverage report](evidence/rohwer-combined-coverage-20261212.json)
counts every potential trial, including controls that depend on earlier
responses. Between 45 and 93 histories per case still lack a terminal
outcome. Histories can be shared across cases. Two of the missing controls
are [required by all 123](outputs.md#which-rohwer-partitions-resume-next).
The auditor therefore did not score these cases. Zero recovered cases here
means scoring has yet to run.

## Interpreting the simulations

The reading-group question is whether fixed biochemical reaction rules can
produce responses that depend on earlier stimulation. In an ODE model,
`dx/dt = f(x, parameters)`, the reaction function and parameters can stay fixed
while the molecular state `x` changes. An earlier stimulus can therefore change
the response to a later probe without changing the network's wiring.

That observation alone is not a strong learning claim: ordinary dynamics can
retain history. The experiments add delayed probes, repeated or paired inputs,
and matched controls to distinguish specific response effects from ongoing
drift or accumulated material. Agreement between independent numerical engines
then checks whether the computed responses survive a change of implementation.

For a first session, use the [executed memory notebook](https://github.com/m9h/GRN_ODE/blob/python-memory-replication/python/examples/memory_lab.ipynb)
and its [results guide](https://github.com/m9h/GRN_ODE/blob/python-memory-replication/python/RESULTS.md).
The five introductory models are MAPK signaling models, four from one Markevich
family; they should not be presented as five independent kinds of biological
network. The larger catalog broadens the model coverage and provides reference
cases for the SBML and JAX implementation work.

## What is finished, and why other work continues

All 35 baseline models pass independent numerical comparisons. Single-input
and repeated-stimulation comparisons each cover 538 cases; paired stimulation
passes 4,205 of 4,208. These counts measure numerical validation, not the number
of networks proven to learn. Some below-resolution response labels and three
paired cases remain unresolved. The more elaborate conditional-breaking audit
has 27 passing whole-model audits. See the [current results and evidence](../README.md#2-regulatory-network-memory).

The expensive extension enumerates stimulation histories and their controls,
checks full trajectories, and replays conditional decisions. Some models need
thousands of integrations. A small subset advances slowly, stops at numerical
limits, or produces disagreements between solvers. Cloud queues and evidence
preservation add elapsed time independently of integration time.

The [Fuss execution-cost audit](evidence/fuss-execution-cost-audit-20261129.json)
quantifies one bottleneck. Its 1,785 completed trajectories have these recorded
integration times:

| Solver request | Completed trajectories | Median time | Longest time |
|---|---:|---:|---:|
| COPASI | 457 | 6.8 seconds | 3.8 minutes |
| Refined COPASI | 457 | 5.9 seconds | 4.5 minutes |
| Radau | 444 | 40.2 minutes | 3.6 hours |
| Refined Radau | 427 | 68.3 minutes | 5.4 hours |

These are timings for different completed subsets and tolerances, not a
controlled speed benchmark. Completed Radau integrations alone account for
972.6 accumulated hours across jobs; that is integration time, not elapsed
calendar time. The workflow caps a job at six hours and its integration command
at five and a half hours. It reuses complete saved trajectories, but an unfinished
integration restarts from the beginning. The retained records contain 160 previous
incomplete attempts with over 7.3 billion recorded right-hand-side evaluations.
Their exact lost wall time is unavailable. All 32 partitions still gained
complete trajectories in their latest execution, so this is slow progress with
restart overhead, rather than evidence that every partition is stuck.

The [complete request inventory](evidence/fuss-remaining-request-inventory-20261129.json)
now identifies every one of the 5,236 original trajectory requests. Of the 3,451
remaining requests, 29 have an interrupted integration and 3,422 have not started:

| Solver request | Unstarted | Interrupted |
|---|---:|---:|
| COPASI | 852 | 0 |
| Refined COPASI | 852 | 0 |
| Radau | 852 | 13 |
| Refined Radau | 866 | 16 |

The sequential branch loop leaves 1,704 native requests waiting behind earlier
Radau requests. The [implemented request runner and collector](https://github.com/m9h/GRN_ODE/blob/57cf4c983fb60d46cda18d4e3d2c9b2a49304e64/python/results/catalog-breaking-fuss-request-scheduling-20261129/README.md)
gives each of the 1,747 unfinished Radau requests a separate job and groups the
1,704 native requests into 54 jobs of at most 32 requests. The original equations,
inputs, tolerances and all 1,785 completed-array identities are preserved.
Its [215-test local gate](evidence/fuss-request-collector-readiness-20261130.json)
checks request equivalence, complete scheduling coverage, artifact admission,
failure capture and assembly of old and new arrays. The unchanged branch auditor
reproduces agreement, disagreement and solver-failure outcomes on synthetic
fixtures. All 53 bound source and input files verify against the published commit.
The collector preserves the original ZIPs, excludes interrupted requests from
completed coverage, and requires the full request union before running the
unchanged eighteen-case auditor. A single 33-request pilot is accepted with a
matching [215-test Linux gate that now passes](evidence/fuss-request-pilot-linux-gate-20261130.json).
[All 33 pilot outputs now verify](evidence/fuss-pilot-results-20261212.json).
A subsequent batch schedules another 1,713 requests across 94 jobs.
The [first 41 follow-up outputs](evidence/fuss-followup41-20261212.json) add 1,312
complete trajectories. After a further 20 submissions, 1,685 jobs remain unscheduled. Individual requests could still
exceed a hosted runner's time limit.

The inventory rechecks all 457 existing branch records and binds their array
hashes to the completed numerical audit. [All 192 original input files across
the 32 partitions also verify](evidence/fuss-remaining-request-inputs-20261129.json).
It does not reread the full numerical arrays or claim new trajectories or cases.
All 1,309 branches, 5,236 requests and eighteen selected cases remain required.

A useful teaching example does not depend on completing this exhaustive
benchmark. The broader all-35 validation goal remains open, with its original
scope retained. A documented negative result can complete a diagnostic; missing
controls and unfinished trajectories cannot be counted as validated cases.

## What the Fuss comparisons establish

For [BIOMD0000000069](https://github.com/m9h/GRN_ODE/blob/57cf4c983fb60d46cda18d4e3d2c9b2a49304e64/python/models/BIOMD0000000069.xml),
the [16 December audit of 116 jobs](evidence/fuss-full-20261216.json)
checked 1,764 additional trajectories against the inventory of 1,785 original
ones. **All 3,635 available pairs agreed within tolerance.** The
[comparison report](evidence/fuss-pairs-full-20261216.json) separates comparisons
across solvers from comparisons between settings of the same solver.

| Available trajectories for one experimental history | Histories | Pairs checked |
|---|---:|---:|
| COPASI and SciPy Radau, each at two settings | 464 | 2,784 |
| Both COPASI settings and one Radau run | 3 | 9 |
| Both COPASI settings only | 842 | 842 |

Only **467 of 1,309 histories** have an independent solver comparison.
Every history has both COPASI trajectories. Of 5,236 requested trajectories,
3,549 are verified. Of the remaining 1,687, two tighter Radau jobs timed out
and 1,685 are unscheduled. [Job 65](https://github.com/m9h/GRN_ODE/actions/runs/48946585662/job/150544057653)
last recorded 7,500 of 10,501 segments. [Job 265](https://github.com/m9h/GRN_ODE/actions/runs/48946585662/job/150544060335)
last recorded 8,000 of 9,502. Neither supplied a complete trajectory.

The largest difference was between the two COPASI settings for `srco`
at time 2074.30001. It reached 97.35% of the allowed difference, using
the same error rule as the [Rohwer comparison](#where-the-rohwer-solvers-disagree).
All 18 cases still require the full protocol and controls.

### Check the saved evidence

The [initial log](evidence/fuss-pairs-20261212.jsonl.gz) has one JSON
record per history with trajectory hashes, missing solver requests, and
the maximum error for each measured variable. The [first 80 additions](evidence/fuss-pairs-additions-20261212.jsonl.gz)
and [next 32](evidence/fuss-pairs-additions41-20261212.jsonl.gz) fill previously empty histories. The first replay computed 3,188 pairs
from the raw arrays. Matching input hashes let us carry those results
forward and compute the 112 new COPASI comparisons. The [shared controls](evidence/fuss-pairs-shared-20261215.jsonl.gz)
added 50 comparisons. The [rest of the submitted jobs](evidence/fuss-pairs-full-20261216.jsonl.gz)
added 285. From the hub root, check
the log hash, pair selection, maxima and totals with the standard library.

```sh
python3 -B scripts/check_fuss_log.py
```

### Repeat the numerical comparisons

The [array replay](../scripts/inspect_fuss_pairs.py) also needs the raw
files. Use a clean GRN_ODE checkout at
`57cf4c983fb60d46cda18d4e3d2c9b2a49304e64` with its Python dependencies,
the 32 original evidence directories named `partition-0` through
`partition-31`, and the retained [collector](https://github.com/m9h/GRN_ODE/blob/57cf4c983fb60d46cda18d4e3d2c9b2a49304e64/python/scripts/collect_fuss_requests.py)
output matching the [116 audited jobs](evidence/fuss-full-20261216.json).
The collection includes the two pilot jobs. Its JSON and extracted evidence
are stored outside this hub. Use a new output filename.

```sh
../GRN_ODE/python/.venv/bin/python -B scripts/inspect_fuss_pairs.py \
  ../GRN_ODE /path/to/collection/collection.json \
  docs/evidence/fuss-full-20261216.json comparisons.jsonl \
  --originals /path/to/originals > replay.json
```

Compare the SHA-256 of `comparisons.jsonl` with `comparison_log_sha256`
in the summary. The replay checks every available pair. It performs no
new integrations and does not run the final case auditor. For the incremental
version, pass `--reuse-dec12` to reuse the earlier log only where the complete
set of trajectory hashes is unchanged. Both modes write the same log format.

### Which Fuss controls come first?

The [case inventory](evidence/fuss-control-coverage-20261212.json) shows that
each of the 18 cases could require 85 histories, including the untreated
baseline. Thirteen are common to every case. The remaining 72 in each
case are unique. That gives 13 + 18 × 72 = 1,309 histories across the model.

Four shared histories originally had all four solver trajectories. The other
nine had two COPASI trajectories each. The [20-job run](https://github.com/m9h/GRN_ODE/actions/runs/48954112907)
supplied both missing Radau settings for each of those nine and for one extra
history in `srco__up--srci__up`. The [submission](evidence/fuss-control-submission-20261212.json)
and [verified results](evidence/fuss-shared-20261215.json) cover distinct jobs
from the two earlier runs. This snapshot combines the 20 new results with the
previous 43 verified jobs. It freezes the earlier run at its 12 December
checkpoint. [All 3,350 comparisons](evidence/fuss-pairs-shared-20261215.json)
passed, including the 50 new comparisons. All 13 shared histories now have
four trajectories apiece.

#### Why equal measurements can send the search down different paths

The [first trial](evidence/fuss-first-trial-20261215.json) asks whether raising
`srci` changes the effect of prior `srco` stimulation on a later cue. We checked
the untreated baseline and eight combinations of history, intervention and
cue or sham. All six pairwise comparisons passed for each of the nine
histories. The four calculations use two solvers, COPASI and SciPy Radau,
each at two precision settings.

For each intervention condition we subtract the sham from the cue response,
then compare previously stimulated and naive systems. The controlled
classification agrees across all four calculations.

| Readout | What the first trial supports |
|---|---|
| PTP | The history effect fell from about 0.279 to 9.72 × 10⁻¹⁰, below the estimated numerical resolution of 4.14 × 10⁻⁷ after intervention. This meets the criterion for at least a halving. |
| srca, srcc and Cbp | No history effect was resolved at rechallenge. |

The literal MATLAB decision rule can make a different distinction. For
`Cbp`, the pre-cue and cue means were **equal within each run**. The relevant
test is `cue ≤ pre / 1.5`. Both COPASI runs returned zero, so the test passed.
The first Radau run returned about −2.56 × 10⁻³⁰⁹, which also passed. Tighter
Radau returned about +2.22 × 10⁻³⁰⁸, which failed. The standard solver pair
therefore sends `srca` and `srcc` to trial two. The tighter pair also sends
`Cbp`. All four estimates of the change in Cbp are zero. A change in search
path here provides no evidence of biological reversal.

This result is limited to trial one. The two continuation paths remain
distinct and the full case is open. To replay the trial with the pinned
checkout and the 63-job collection, use the same inputs as for the numerical
replay above.

```sh
python scripts/fuss_first_trial.py /path/to/GRN_ODE /path/to/collection/collection.json \
  docs/evidence/fuss-shared-20261215.json --originals /path/to/partitions
```

To reproduce the selection from the pre-submission snapshot, use the
same pinned checkout as for the array replay. This [script](../scripts/fuss_case_coverage.py)
reads the retained log and scheduling inventory without dispatching jobs.

```sh
../GRN_ODE/python/.venv/bin/python -B scripts/fuss_case_coverage.py ../GRN_ODE
```

### How much of the Fuss calculation repeats?

Before the 20 new submissions, many of the 1,705 unscheduled Radau runs began with
the same stimulation history. For example, two experiments can follow the
same training sequence and then apply different probes. We compared
[the ordered solver calls](evidence/fuss-shared-intervals-20261212.json)
before the histories diverge. We matched start and end times, reset values,
the sampling grid and the solver setting. We counted each common initial
sequence once per setting. Calls after a divergence always count separately.

| Radau setting | Unscheduled runs | All intervals | Distinct intervals after grouping common starts |
|---|---:|---:|---:|
| Standard | 852 | 6,287,016 | 1,030,835 |
| Tighter | 853 | 6,297,517 | 1,031,835 |

**83.6% of these intervals repeat.** Integration costs vary by interval, so
this fraction cannot predict the time saved. In 871 original Radau trajectories,
we compared adjacent histories after sorting by their sequences of solver
calls, separately for each setting. Of 863 pairs that shared a starting
sequence, 211 differed at the bit level in the shared portion. The largest
difference was less than 0.000002 times the allowed error. The stored samples
do not establish the exact internal state at a reset. This check made no
substitutions and did not reduce the number of required runs.

To reproduce the interval counts with the same checkout, run

```sh
../GRN_ODE/python/.venv/bin/python -B scripts/fuss_shared_intervals.py ../GRN_ODE
```

Add `--check-arrays --originals /path/to/originals` to check the original
trajectories as well. The [script](../scripts/fuss_shared_intervals.py)
uses the two submission inventories from this snapshot.

## A completed diagnostic: François's mixed feedback loop

The native-output capture for **BIOMD0000000539** examines all forty distinct
controls behind six unresolved conditional trials, plus the untreated baseline.
It preserves the original settings and 221,001-sample grid through model time
2210. [All 41 branches were independently audited](evidence/francois-native-capture-audit-20261128.json).

| Outcome | Branches | Interpretation |
|---|---:|---|
| Complete and agreeing | 17 | Both simulators satisfy the frozen comparison criterion |
| Complete but disagreeing | 8 | Full trajectories exist, but numerical agreement is not established |
| COPASI integration failure | 16 | The required endpoint is not reached; the output cannot support the full trial |

The capture contains 41 complete RoadRunner trajectories and 25 complete
COPASI trajectories, plus all 41 raw COPASI outputs and logs. Every failed
COPASI run records exhaustion of the configured 100,000-step limit. Fourteen
also report that an attempted time increment is too small to change the
floating-point clock. Those messages identify numerical limitations at the
recorded settings; they do not prove mathematical divergence or absence of
biological memory.

All eight completed mismatches have their largest scaled error in species `A`.
The maxima range from 3.38 to 8.68 times the allowed error scale. These are
normalized numerical errors, not percentages or biological effect sizes.
The six selected conditional trials remain unresolved because required controls
are incomplete. The original inventory is still 80 passing and 38 failing cases
out of 118; this targeted capture does not replace the full case inventory.

The [evidence release](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-francois-native-capture-20261128)
contains all 41 unchanged original ZIPs, complete selection metadata, checksums,
the recorded audit, and an offline reproduction guide. A [fresh download of all 44 release assets](evidence/francois-native-release-verification-20261128.json)
matches the original bytes and reproduces the complete frozen audit, including
all six unresolved trial outcomes. A successful workflow means the attempt was
captured and audited, including failures.

### Where the François calculations first disagree

The [replay of all 118 case decisions](https://github.com/m9h/GRN_ODE/tree/daa64bca326da990e1dba4a6a69018253d98a3a0/python/results/catalog-breaking-francois-recovery-20261212)
reproduced 80 passes and 38 unresolved cases. The latter could require 1,581
distinct histories, including the untreated control. In the original summary
checks 1,228 agreed, 249 disagreed and 16 were incomplete. Another 88 are
alternative histories that an earlier decision could trigger.

**Would simply appending the missing samples fix the results?** All 16 short
COPASI records had already diverged from RoadRunner. Across 3,002,226 matched
times, 1,881 observations exceeded tolerance, all for species `A`. We excluded
the terminal off-grid row from each record and used no interpolation.

For a third opinion, we chose the untreated control and the interrupted history
with the largest observed discrepancy (17). The [four Radau runs](https://github.com/m9h/GRN_ODE/actions/runs/49042189031)
used two precision settings with the same implementation. A value above one
in the table exceeds the original tolerance. The denominator is
`1e-7 + 2e-5 × max(|x|, |y|)` for each pair of values.

| History and comparison | Times compared | Largest difference relative to tolerance |
|---|---:|---:|
| Untreated, worst of six pairwise checks | 221,001 each | 0.000625 |
| History 17, Radau vs tighter Radau | 221,001 | 0.00142 |
| History 17, RoadRunner vs tighter Radau | 221,001 | 9.548 |
| History 17, COPASI vs tighter Radau | 181,011 | 1.024 |
| History 17, RoadRunner vs COPASI | 181,011 | 10.572 |

The three largest discrepancies for history 17 all involve `A` at model time
1494.50001. COPASI and tighter Radau exceeded tolerance at just that point
before COPASI stopped. The two Radau settings agree, but we cannot establish
which trajectory is correct from this comparison. We selected an extreme
case after seeing the data, so its result cannot estimate how common the
problem is. [Full comparisons and archive checksums](evidence/francois-radau-20261215.json)
preserve the distinction between complete and interrupted runs. No case
changed status.

## Progress can be real without completing a case

The [Fuss audit of all requested outputs](evidence/fuss-terminal-output-audit-20261128.json)
adds 119 complete trajectories, for 1,785 in total, while preserving every
previous array. Its 427 completed branches pass all 2,562 comparisons. All 32
selected jobs are terminal and every output is audited, yet every partition
still contains unfinished computations. The full 1,309-branch, eighteen-case
plan requires 5,236 trajectories. Finishing a time-limited cloud job therefore
does not mean that its assigned scientific computation has finished.

The [updated Rohwer audit across both stages](evidence/rohwer-new59-combined-audit-20261129.json)
now verifies 10,463 complete trajectories and 2,410 completed diagnostic outcomes.
[All 59 newly collected original ZIPs](evidence/rohwer-new59-download-verification-20261129.json)
match their recorded sizes and hashes. They add 1,526 trajectories and 347
completed outcomes: 327 agreements, eleven mismatches and nine integration
failures. The failures remain part of the result, rather than being discarded.

[All 239 earlier original ZIPs and payloads were rechecked](evidence/rohwer-new59-incremental-verification-20261129.json).
Every previously available branch result is unchanged, preserving all 8,937
previously verified trajectories. The [32 generation-3 first-stage outputs](evidence/rohwer-generation3-complete-output-audit-20261128.json)
still contribute 2,406 trajectories. Later controls now contribute 8,057
trajectories and 1,834 completed outcomes: 1,728 agreements, 59 mismatches and
47 integration failures. The [partition-23 recovery and continuations for
partitions 0, 1, 2 and 44](evidence/rohwer-recovery-output-audit-20261128.json)
remain included alongside the new originals.

That full audit has no verification errors, but 9,264 required branch outcomes
are missing or incomplete. The full case replay cannot yet run, so no case recovery
is claimed. All 11,674 required branches, 512 later-control partitions and 123
selected cases remain in scope.

The [next five original outputs](evidence/rohwer-next5-incremental-audit-20261129.json)
add 100 complete trajectories and 22 agreeing diagnostic outcomes, with all
132 terminal comparisons passing. [Their 319.5 MB of original ZIPs match the
recorded sizes and hashes](evidence/rohwer-next5-download-verification-20261129.json).
[Rechecking all 298 earlier original ZIPs and payloads](evidence/rohwer-next5-prior-evidence-verification-20261129.json)
preserves their 7,913 trajectories and every recorded outcome. The new partitions
also contain five interrupted branches and 78 unstarted branches; those remain
explicitly incomplete.

The new records do not overlap any previously collected branch in the full
audit. Adding them gives cumulative coverage of 10,563 trajectories and 2,432
completed diagnostic outcomes, with 9,242 missing or incomplete branches. This
is an incremental coverage calculation referencing the preceding full audit,
not a fresh execution of the combined numerical auditor or the case replay.
The original selection still requires all 512 partitions and 123 cases, and
208 original jobs were pending at this capture. No case recovery is claimed.
The 32 completed first-stage diagnostic outputs, the separate partition-23
recovery and continuations for partitions 0, 1, 2 and 44 remain included through
the preceding full audit.

The latest [251 transfer receipts](evidence/ciliberto-251-receipt-audit-20261212.json)
cover 610.7 GB. The [51 new manifests](evidence/ciliberto-51-fresh-manifests-20261212.json)
match the retained bytes. Their [255 chunks](evidence/ciliberto-51-release-metadata-20261212.json)
were checked against release metadata only.

The preceding [200 audited transfer receipts covered 485.6 GB](evidence/ciliberto-200-receipt-audit-20261130.json).
That capture added 132 receipts while retaining all 68 earlier identities.
[Fresh downloads reproduce all 132 new manifests](evidence/ciliberto-132-fresh-manifests-20261130.json),
and [release metadata verifies their 660 chunks](evidence/ciliberto-132-release-metadata-20261130.json).
That check does not freshly download the chunk bytes or validate trajectories.
The [expanded configuration](evidence/ciliberto-expanded-audit-source-20261130.json)
passes 22 focused tests and [preserves the full scientific scope](evidence/ciliberto-expanded-audit-scope-20261130.json).
The [134 additional archive audits](https://github.com/m9h/GRN_ODE/actions/runs/48946465287)
were submitted separately, preserving the 66 earlier audit identities. The
[first 10 results](evidence/ciliberto-expanded10-20261212.json) add 270 agreeing
branches. The [last 51 submissions](evidence/additional-submissions-20261212.json)
use a [new source revision](https://github.com/m9h/GRN_ODE/commit/4e5ebcb2362f969f1006144e102adaee483a1f87)
that excludes the earlier 200 from scheduling. All 207 local tests passed.

The preceding 68-receipt capture covered 166.3 GB. The [earlier eight receipt audits](evidence/ciliberto-new8-receipt-audit-20261129.json)
retain all 58 earlier receipt identities and original ZIP hashes. [Fresh downloads
of the eight manifests](evidence/ciliberto-new8-fresh-manifests-20261129.json)
match the retained bytes, and [release metadata matches their 40 chunks](evidence/ciliberto-new8-release-metadata-20261129.json).
Those checks establish archive identities and recorded transfer provenance.
The [next two receipts](evidence/ciliberto-new2-receipt-audit-20261129.json), for
partitions 68 and 69, add 4.92 GB of preserved original archives. Every earlier
receipt ZIP hash and all 66 earlier identities were rechecked. The
[two freshly downloaded manifests](evidence/ciliberto-new2-fresh-manifests-20261129.json)
match the retained copies; [current metadata for all ten chunks](evidence/ciliberto-new2-release-metadata-20261129.json)
matches their recorded sizes and digests. This check did not download those
chunk bytes or rerun their numerical audits. The already accepted numerical
audit pilot remains tied to its original 66-receipt inventory; these additional
receipts remain available for a subsequent audit batch.
Independent reconstruction and numerical audit of the full archive set remain
pending; these preservation results add no scientific passes. Separately,
partitions [200](evidence/ciliberto-partition200-release-20261129.json) and
[201](evidence/ciliberto-partition201-release-20261129.json) have release copies
whose freshly downloaded chunks reproduce their original ZIP checksums.
Their [fresh numerical audits](evidence/ciliberto-partitions200-201-release-reproduction-20261129.json)
now reproduce every earlier numerical result and payload hash. Recovered
[partition 43 also has a permanent release copy](evidence/ciliberto-partition43-release-20261129.json),
and its [fresh download reproduces the full audit](evidence/ciliberto-partition43-release-reproduction-20261129.json).
Together these three release reproductions check 324 trajectories, 81 agreeing
branches and 486 passing comparisons. These are preserved results, not newly
computed trajectories or recovered cases. All original ZIPs remain retained.

The remaining [55 archive transfers are now accepted](evidence/ciliberto-55-transfer-gate-20261129.json)
in a [separate workflow run](https://github.com/m9h/GRN_ODE/actions/runs/46212966391).
Its [Linux gate passes all 181 tests and verifies the pinned full inventory](evidence/ciliberto-55-transfer-linux-validation-20261129.json).
All 55 actual transfer jobs were queued at capture, and none duplicates the
196 previously accepted transfers or the separately preserved outputs. Their
129.6 GB of source archives contain already computed results. Successful
transfer is still only preservation evidence; reconstruction, numerical audit
and the full 74-case replay remain separate requirements.

The [new cloud archive-audit worker](https://github.com/m9h/GRN_ODE/blob/9a72069c47a0b3aef5c59aa2caccc89b919d69e2/python/results/catalog-breaking-ciliberto-release-audit-20261129/README.md)
addresses the next step. It reconstructs one original ZIP, verifies every payload
file, and uses the existing numerical partition validator to reload trajectories,
compare solvers and compute response windows. Its 16 GiB temporary-storage
budget avoids accumulating the entire 620.6 GB collection locally. The original
archives and numerical kernels remain unchanged.

Seventeen focused local tests check agreement with the original validator for
agreeing, disagreeing and interrupted synthetic data, plus source and archive
identity checks. The complete scope check still includes 7,334 branches and
74 cases. The [single real-archive pilot](evidence/ciliberto-cloud-audit-pilot-20261129.json)
now [passes its Linux gate](evidence/ciliberto-cloud-audit-linux-gate-20261129.json):
all 198 tests pass, the complete original input scope reproduces, and all 66
available archive receipts match the frozen numerical sources. The
[completed pilot output now verifies](evidence/ciliberto-release-audit-pilot-result-20261130.json):
108 trajectories cover all 27 selected branches, and all 162 comparisons pass.
The remote worker freshly reconstructed the preserved archive and performed the
full numerical audit. The local verification binds its output to the exact
source, inputs, archive and branch inventory; it does not claim a second local
numerical replay. The [next 65 original-partition audits are accepted once](evidence/ciliberto-release-audit-next65-20261130.json)
at the same frozen source. Their [matching Linux gate passes 198 tests](evidence/ciliberto-release-audit-65-linux-gate-20261130.json)
and reproduces the full scope. All 65 actual job IDs are bound, and all jobs were
queued at that capture. [The first two collected outputs now verify](evidence/ciliberto-next65-first2-results-20261130.json):
216 trajectories cover 54 agreeing branches, with 324 passing comparisons.
[The remaining 63 outputs now verify](evidence/ciliberto-complete65-audit-20261212.json).
The 65-partition total includes the two earlier results. It covers 7,020
trajectories, 1,755 agreeing branches and 10,530 passing comparisons.
The workers performed no new numerical integration.
These early checks preceded the [complete selected-case replay](#the-74-ciliberto-cases-after-all-controls-arrived).

The [latest Vilar audit](evidence/vilar-terminal-checkpoint-audit-20261128.json)
checks every output from two terminal continuation runs. Four newly audited
attempts add 2,088 observations after 352 million solver steps and 16.09 hours
of recorded integration time. The already audited partition-9 parent remains
preserved and is not counted again as new progress.

| Partition | Latest saved samples | Required samples |
|---|---:|---:|
| 8 | 14,214 | 30,001 |
| 9 | 14,843 | 30,001 |
| 11 | 14,327 | 30,001 |
| 16 | 13,965 | 30,001 |

All prior samples are preserved bit for bit. None of these four integrations
has completed; none adds a passing case. The thirteen previously completed
partitions and 39 arrays remain unchanged. The [checkpoint supplement](https://github.com/m9h/GRN_ODE/releases/tag/precision-vilar-terminal-20261128)
preserves all five terminal output ZIPs and four direct-parent ZIPs with an
offline reproduction guide. A [fresh download reproduces the progress and lineage audit](evidence/vilar-terminal-release-verification-20261128.json)
without new simulations. These measured
costs explain why exhaustive numerical validation needs an explicit budget and
stopping criteria.

The [12 December Marhl audit](evidence/marhl-original695-audit-20261212.json)
checks all 1,520 tasks. It preserves the previous 318 complete trajectories and
adds 524. All six pairwise comparisons pass for each of 59 complete branches
on its original time grid. The other 321 branches are incomplete. None of the
12 selected cases has all required controls.

The [earlier Marhl audit](evidence/marhl-original170-full-audit-20261129.json)
includes 170 newly collected original outputs found by refreshing all six
original batches. They add 121 complete trajectories and 49 checkpoints while
preserving all 189 previously verified trajectories and all 27 earlier branch
audits. The available evidence now contains 310 complete trajectories and 34
agreeing branches across 204 passing comparisons. The
[full twelve-case replay](evidence/marhl-original170-case-replay-20261129.json)
includes every one of the 1,520 task records and 380 branch records. All twelve
cases still lack required controls; none is recovered. The task inventory
contains 310 completed trajectories, 98 checkpoints and 1,112 pending outputs.
There are no verification errors or new contradictions with the retained
historical response windows. The preceding [twelve-output audit](evidence/marhl-full-output-audit-20261129.json)
and its [full case replay](evidence/marhl-full-case-replay-20261129.json) remain
preserved as earlier snapshots.

The continuation capture also explains several execution gaps. Three more jobs
expired after waiting 24 hours for a runner, bringing the bound continuation
queue expirations to ten. Another job lost communication with its runner and
left no output. Fifteen bound outputs remain unavailable at that capture,
including two running and two queued jobs. Seven additional tasks were never
created because their validation gate expired. These execution gaps are not
numerical or biological findings.

The earlier [Marhl evidence release](https://github.com/m9h/GRN_ODE/releases/tag/precision-marhl-retained-20261128)
retains 273 original ZIPs and parent checkpoints. Its [fresh download audit](evidence/marhl-retained-release-verification-20261128.json)
reproduces the frozen task, branch and case results from that snapshot.
The [twelve continuation ZIPs](evidence/marhl-twelve-downloads-20261129.json)
and [170 newly collected original ZIPs](evidence/marhl-170-original-downloads-20261129.json)
are retained separately with verified sizes and hashes. All 455 original and
ancestor archives are retained, and the full 1,520-task, 380-branch, twelve-case
selection remains unchanged. The [refreshed original-job inventory](evidence/marhl-original-output-inventory-20261129.json)
records 1,050 queued, four running, 54 cancelled and four failed original jobs
without outputs at capture; later continuation evidence takes precedence where
it exists. These are recorded queue states, not a prediction of completion time.

The [next task-35 continuation](evidence/marhl-task35-checkpoint-audit-20261129.json)
adds 18,900 samples after 14,420.6 seconds (about four hours) and 8,689,488 new
right-hand-side evaluations. All 59,500 parent observations remain bit-identical.
The checkpoint now holds 78,400 of 221,001 samples, reaching model time 784 of
2,210. This is a resumed high-precision `mpmath` integration; its saved progress
is retained, but it has not reached the endpoint needed for a response comparison.

The unchanged full auditor rechecks all 1,520 tasks and 380 branches and
[replays all twelve selected cases](evidence/marhl-task35-case-replay-20261129.json).
Every earlier complete trajectory and branch result is preserved. Counts remain
310 complete trajectories, 98 checkpoints and 1,112 pending tasks, with no newly
completed case. All 455 earlier archives were rehashed, and the new original ZIP
is retained alongside them. The local audit validates the portable checkpoint
data and its lineage; validating exact solver restart state requires the matching
Linux environment. No new simulation was launched to perform these checks.

The [next five original outputs](evidence/marhl-original5-full-audit-20261129.json)
complete five trajectories and one additional branch comparison. All 310
earlier complete trajectories and 34 branch audits remain unchanged. Marhl now
has 315 complete trajectories and 35 agreeing branches, with all 210 comparisons
passing. [The five new ZIPs and all 456 prior archives verify](evidence/marhl-original5-download-verification-20261129.json),
and all 461 original and ancestor archives remain retained.

The unchanged full auditor again evaluates all 1,520 tasks, 380 branches and
[twelve selected cases](evidence/marhl-original5-case-replay-20261129.json).
There are 98 checkpoints and 1,107 pending tasks. Every selected case still lacks
required controls, so this addition recovers no case. The refreshed inventory
includes every one of the 1,526 original jobs, including their validation jobs;
runner failures and queued computations remain distinct from numerical results.

Five of those original jobs failed during GitHub metadata lookup before the
numerical worker started and left no output. Their task indices are 82, 83, 84,
87 and 815. The [targeted recovery](evidence/marhl-failed-preparation-recovery-20261129.json)
retains the original logs and complete parent inventories, rechecks absence of
an artifact before starting, and keeps every other task in the full selection.
The underlying HTTP cause was not captured by the original wrapper and remains
unknown. Bounded metadata retries and explicit preparation-failure diagnostics
improve orchestration without changing the scientific computation.

The [published recovery and reproduction guide](https://github.com/m9h/GRN_ODE/blob/33c3c1d068e36b57b7d9070ebc5957b1faa7baac/python/results/catalog-breaking-marhl-failed-output-20261129/README.md)
documents 113 distinct focused local tests and a fresh compatibility replay.
All 1,520 task judgments are preserved, all 35 completed branch reports are
byte-identical, and all twelve case results are unchanged. All 37 bound source
and input files verify against the published commit. The
[accepted workflow](https://github.com/m9h/GRN_ODE/actions/runs/46219982679)
was submitted once and has now passed its
[347-test Linux gate](evidence/marhl-failed-preparation-linux-gate-20261129.json)
in 233.59 seconds. The gate also reproduces the complete original scope and
checks both recovery inventories. All five actual job IDs are now bound into
the full selection, preserving the other 1,515 rows, every earlier recovery and
checkpoint ancestry, and all 461 existing archives. That gate established
readiness. The [five completed recovery jobs now have verified outputs](evidence/marhl-five-recovery-output-audit-20261130.json):
tasks 84 and 815 complete their trajectories, while tasks 82, 83 and 87 retain
checkpoints with 171,883, 138,630 and 33,440 saved observations respectively.
The three interrupted computations are not numerical failures or complete
trajectories. A full replay of the selected inventory now verifies 317 complete
arrays and the same 35 agreeing branches, preserving every earlier complete
array identity. All twelve selected cases remain incomplete. The
[five new original ZIPs verify](evidence/marhl-five-recovery-downloads-20261130.json),
and 466 original and ancestor archives are retained. This update refreshes only
the five-task recovery run; snapshots for other pending runs remain historical.

The [three checkpoint continuations are now accepted and bound](evidence/marhl-three-checkpoint-continuation-20261130.json)
to the exact parent tasks 82, 83 and 87. Their matching Linux gate passes 347
tests, reproduces the full 1,520-task scope and preserves the other 1,517
selection rows. [All three outputs now verify](evidence/marhl-three-outputs-20261212.json).
Task 82 completed. Tasks 83 and 87 preserved partial checkpoints and have
[another continuation](https://github.com/m9h/GRN_ODE/actions/runs/48946666052).
The [six original runs](evidence/marhl-six-original-runs-20261212.json) ended
with 695 additional archives and 407 missing outputs among the 1,102 previously
pending tasks. Completed tasks 84 and 815 were not repeated.

These computations make particular dynamical behaviors and numerical limits
inspectable. They do not establish consciousness, cognition in every biological
network, or the broader metaphysical interpretation discussed in the ingress
paper.
