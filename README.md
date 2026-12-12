# SF Cog Sci reading group · Ingressing Minds

A reading and computational-project guide for discussing Michael Levin's
*Ingressing Minds: Causal, Non-Physical Patterns In-Form Natural, Synthetic, and
Hybrid Embodiments*. Follow the readings, inspect working examples, and connect
claims about intelligence and agency to specific models and measurements.

## Start here

- **Tuesday, 15 December meeting:** [progress review, ready-to-show examples and discussion plan](docs/meeting-2026-12-15.md).
- **See the computational outputs:** [plots, the 35-model results, and current cloud work](docs/outputs.md).
  Start here to see what is finished and what the ongoing computations produce.
- **Read the paper:** [Levin, Philosophies 11(5), 161 (2026)](https://www.mdpi.com/2409-9287/11/5/161)
  · [DOI](https://doi.org/10.3390/philosophies11050161).
- **Explore the companion resource:** [ingressingminds.com](https://ingressingminds.com/)
  · [interactive tour](https://ingressingminds.com/tour/). This is an independently
  made guide; its site states that it is not affiliated with Levin, his lab, or Tufts.
- **Choose a project:** the three tracks below move from sorting to biochemical
  memory to self-reference.
- **Follow the argument visually:** [all 15 figures explained](docs/figure-guide.md),
  with their evidential role, links to our projects, and proposed Figure 5–6 experiments.
- **Prepare for discussion:** [reading and discussion guide](docs/discussion-guide.md).
- **Find sources:** [annotated references](REFERENCES.md)
  · [BibTeX bibliography](references.bib).

You can start without installing anything: all three projects contain executed
notebooks and saved figures. Installation and reproduction
instructions live with each project's code.

## The three computational projects

Figures **8** (logical dynamics) and **14** (sorting) directly anchor two tracks.
The network-memory track follows studies cited in the text, especially reference
212; Figure 10C connects learning to the proposed spectrum conceptually.
Figures 5–6 motivate additional mathematical projects that are
[proposed, not yet implemented](docs/figure-guide.md#concrete-extensions-for-figures-5-and-6).

| Project | Central question | Start with | Status |
|---|---|---|---|
| **1. Self-sorting arrays** | How do local policies, damage and our choice of progress metric shape apparent problem-solving? | [Sorting fork](https://github.com/m9h/cell_research) · [three notebooks](https://github.com/m9h/cell_research/tree/main/examples) | Runnable examples, controls and replay |
| **2. Regulatory-network memory** | How can fixed reaction equations produce responses that depend on stimulation history? | [Python replication](https://github.com/m9h/GRN_ODE/tree/python-memory-replication/python) · [executed notebook](https://github.com/m9h/GRN_ODE/blob/python-memory-replication/python/examples/memory_lab.ipynb) | 35 baseline models and 538 retention cases; eight broader demonstrations on five models with three simulators |
| **3. Logical paradoxes as dynamical systems** | What behavior follows when truth-value revision becomes an iterated map? | [Paradox dynamics](https://github.com/m9h/paradox-dynamics) · [executed notebook](https://github.com/m9h/paradox-dynamics/blob/main/examples/paradox_lab.ipynb) | Nine maps, exact and floating arithmetic, 24 recorded experiments |

### 1. Self-sorting arrays

Individual array elements execute local sorting policies. We can disable some
elements, mix policies, and ask whether the collective still sorts or clusters.
Read [Zhang, Goldstein and Levin](https://arxiv.org/abs/2401.05375), then inspect
our fork's [model and measurement notes](https://github.com/m9h/cell_research/blob/main/docs/methods.md).

Try this example before opening the first notebook:

```text
[2, 4, 1, 3] → [2, 1, 4, 3]
```

Adjacent out-of-order pairs increase from 1 to 2, while total inversions decrease
from 3 to 2. Whether this looks like a setback depends on the metric.
The notebooks compare progress measures, damage definitions and shuffled-label
controls. They are controlled experiments using repaired code; they do not claim
to reproduce the original paper's numerical figures exactly.

### 2. Regulatory-network memory

Read [Biswas, Clawson and Levin](https://pmc.ncbi.nlm.nih.gov/articles/PMC9820177/).
In our selected models, reaction rates and wiring stay fixed; molecular state
changes. Repeated stimulation, paired inputs and delayed probes can then produce
different responses. The [results guide](https://github.com/m9h/GRN_ODE/blob/python-memory-replication/python/RESULTS.md)
includes matched controls that help distinguish cue-specific responses from
continuing drift and material accumulation.

The five models are **MAPK protein-signaling models**, despite the historical
`GRN_ODE` repository name. Four are variants of the same Markevich model family.
The [BioModels guide](https://github.com/m9h/GRN_ODE/blob/python-memory-replication/python/models/README.md)
explains their biology, equations, conserved pools, source papers and provenance.

The educational question is how a fixed system of reaction equations can retain
information about earlier stimulation in its molecular state. Matched controls
ask whether the later response depends on that history; independent simulators
ask whether the numerical result is reproducible. This also supplies reference
cases for SBML import and JAX implementation work. The [validation guide](docs/kinetics-validation.md)
explains the distinction between a useful demonstration, an exhaustive audit,
and a solver failure. These experiments do not establish consciousness or the
paper's broader metaphysical interpretation.

**Completion status, 30 November 2026 UTC:** the basic all-35-model simulations
are finished; the full memory-validation goal remains open.

| Validation stage | Verified result | Remaining work |
|---|---|---|
| Baseline kinetics | 35/35 models pass independent comparisons | Complete |
| Single-input retention | 538/538 stimulation cases pass numerical comparisons | Below-resolution response labels remain unresolved |
| Repeated stimulation | 538/538 cases pass on macOS and Linux | Complete numerical comparison |
| Paired stimulation | 4,205/4,208 cases pass | Three Vilar cases unresolved |
| Conditional breaking | 35/35 initial inventories fully auditable; 27/35 whole-model audits pass | Finish remaining case/control validation and document retained failures |

These counts measure numerical validation, not proof that every network learns.
Completed jobs, software tests and partially verified trajectories do not add
whole-model passes. The evidence links and outstanding work follow below.
A documented disagreement or model-domain limitation can be a completed
scientific result. Missing evidence and unfinished integrations still require
work; completion does not mean forcing every comparison to pass.

The eight models without a passing whole-model breaking audit have different
remaining issues. The [latest original-output inventory](docs/evidence/cloud-output-inventory-20261129.json)
checks all 256 Ciliberto and 512 Rohwer job bindings. All original Ciliberto jobs
have ended, with 255 original archives plus the separately recovered partition 43.
Its archive preservation and numerical audit remain in progress.
Rohwer's latest audit includes the 59 additional original outputs; 213 original
jobs were still running or queued at that inventory capture. The [earlier cloud observation](docs/evidence/cloud-execution-status-20261128T1905.json)
retains other job histories. Terminal jobs are not scientific results until their outputs are audited:

| Model | Current gap |
|---|---|
| [Reduced Goldbeter (3)](https://github.com/m9h/GRN_ODE/blob/12c0693df1d68d1736b274a9364e1ef7b2533b06/python/CATALOG_BREAKING.md#a-domain-limit-exposed-by-the-goldbeter-model) | Four integration failures affect two of eight cases; all 24 dedicated diagnostic attempts also stop before the required endpoint. |
| Tyson (5) | [All 58 cases are now audited](docs/evidence/tyson-full-inventory-audit-20261126.json): 55 pass and three retain failures, with 2,189 branch records and no unresolved conditional decisions. All sixteen original ZIPs are preserved in the [complete evidence release](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-tyson-complete-20261126); a fresh download reproduces the audit. Raw full trajectories are unavailable. The missing-evidence recovery is complete; this is not a whole-model numerical pass. |
| Fuss (8) | [Every requested output is now audited](docs/evidence/fuss-terminal-output-audit-20261128.json): all 32 selected jobs are terminal, with no missing output or collection error. The latest audit verifies 1,785 complete trajectories, adding 119 while preserving all 1,666 earlier arrays byte for byte. All 427 completed branches agree across 2,562 comparisons. [All fifteen newly collected ZIPs match their original sizes and hashes](docs/evidence/fuss-terminal-download-verification-20261128.json). Every partition still contains unfinished computations; the full plan requires 1,309 branches, 5,236 trajectories and an eighteen-case replay. No case or whole-model recovery is claimed. The [execution-cost audit](docs/evidence/fuss-execution-cost-audit-20261129.json) finds 160 recorded earlier incomplete attempts. Completed Radau requests have median times of 40.2 and 68.3 minutes; the job cap is six hours, and unfinished integrations cannot resume their internal solver state. Every partition gained complete arrays in its latest execution, but restart overhead remains. |
| François (25) | [All 41 native capture branches are now audited](docs/evidence/francois-native-capture-audit-20261128.json): 66 full arrays, 17 agreeing branches, eight completed mismatches, and sixteen COPASI failures at the configured 100,000-step limit. Fourteen failures also report clock-resolution warnings. All six selected conditional trials remain unresolved; the original 118-case inventory remains 80 passes and 38 failures. The [native evidence release](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-francois-native-capture-20261128) preserves the raw outputs and logs with an offline reproduction guide; a [fresh download reproduces the full audit](docs/evidence/francois-native-release-verification-20261128.json). This completed capture is a diagnostic result, not case recovery. |
| Ciliberto (28) | Three of 260 first-stage diagnostic branches retain mismatches; the full 74-case replay remains open. [Partitions 0, 200 and 201 have 81 agreeing branches, 324 trajectories and 486 passing comparisons](docs/evidence/ciliberto-three-partition-audit-20261127.json). [Recovered partition 43](docs/evidence/ciliberto-recovered-output43-audit-20261128.json) separately adds 27 agreeing branches, 108 trajectories and 162 passing comparisons. All original jobs have ended: [255 original ZIPs total 620.6 GB](docs/evidence/cloud-output-inventory-20261129.json), with partition 43's recovered output retained separately. Across the two accepted transfer batches, [200 receipts now verify, covering 485.6 GB](docs/evidence/ciliberto-200-receipt-audit-20261130.json). [All 132 newly downloaded manifests match](docs/evidence/ciliberto-132-fresh-manifests-20261130.json), while all 68 earlier receipt identities remain preserved. The published [expanded audit configuration passes 22 focused tests](docs/evidence/ciliberto-expanded-audit-source-20261130.json); its 134 additional audits are not yet submitted. The [eight newly verified receipts](docs/evidence/ciliberto-new8-receipt-audit-20261129.json) retain all 58 earlier identities. [Fresh downloads verify their manifests](docs/evidence/ciliberto-new8-fresh-manifests-20261129.json), and [release metadata confirms their 40 chunks](docs/evidence/ciliberto-new8-release-metadata-20261129.json). The [next two receipts](docs/evidence/ciliberto-new2-receipt-audit-20261129.json) add 4.92 GB of preserved archives: [fresh manifests match](docs/evidence/ciliberto-new2-fresh-manifests-20261129.json), and [metadata verifies all ten chunk identities](docs/evidence/ciliberto-new2-release-metadata-20261129.json). Full numerical audit of that archive set remains pending. The [cloud archive-audit pilot output verifies](docs/evidence/ciliberto-release-audit-pilot-result-20261130.json) after its [198-test Linux gate](docs/evidence/ciliberto-cloud-audit-linux-gate-20261129.json): original partition 1 adds 108 verified arrays, 27 agreeing branches and 162 passing comparisons. The [new orchestration](https://github.com/m9h/GRN_ODE/blob/9a72069c47a0b3aef5c59aa2caccc89b919d69e2/python/results/catalog-breaking-ciliberto-release-audit-20261129/README.md) passes 17 focused local tests and retains the existing numerical validators. The [next 65 preserved-partition audits are accepted](docs/evidence/ciliberto-release-audit-next65-20261130.json), with [the first two outputs now verified: 216 trajectories, 54 agreeing branches and 324 passing comparisons](docs/evidence/ciliberto-next65-first2-results-20261130.json). [All 65 audit jobs have now succeeded](docs/evidence/meeting-cloud-status-20261212.json); the other 63 output checks remain pending. Separate releases preserve partitions [200](docs/evidence/ciliberto-partition200-release-20261129.json) and [201](docs/evidence/ciliberto-partition201-release-20261129.json); [fresh downloads now reproduce both full numerical audits and every payload hash](docs/evidence/ciliberto-partitions200-201-release-reproduction-20261129.json). Partitions [0](docs/evidence/ciliberto-cloud-pilot-verification-20261127.json) and [194](docs/evidence/ciliberto-release-verification-20261127.json) retain their previously verified releases. [Partition 43 is also preserved](docs/evidence/ciliberto-partition43-release-20261129.json), with a [fresh download reproducing its full audit](docs/evidence/ciliberto-partition43-release-reproduction-20261129.json). The remaining [55 archive transfers are now accepted](docs/evidence/ciliberto-55-transfer-gate-20261129.json), with no overlap with existing requests or separate releases. Their [Linux gate passes all 181 tests and verifies the full archive inventory](docs/evidence/ciliberto-55-transfer-linux-validation-20261129.json); all 55 transfer jobs have since produced verified receipts. These jobs preserve existing outputs and perform no numerical integration. All 256 partitions, 7,334 branches and 74 selected cases remain required. Preservation adds no scientific pass. |
| Marhl (30) | The [five-task recovery audit](docs/evidence/marhl-five-recovery-output-audit-20261130.json) adds two complete trajectories and three checkpoints. Audited coverage is **317 complete trajectories and 35 agreeing branches**, with 210 passing comparisons. Every previous complete-array identity is preserved. [All five new original ZIPs verify](docs/evidence/marhl-five-recovery-downloads-20261130.json), and 466 original and ancestor archives are retained. The inventory contains 101 checkpoints and 1,102 pending outputs. [Three checkpoint continuations are accepted and bound](docs/evidence/marhl-three-checkpoint-continuation-20261130.json), their 347-test Linux gate passes, and [all three jobs have since ended](docs/evidence/meeting-cloud-status-20261212.json): one successful and two with failed job statuses. Their new outputs are not yet audited. The complete twelve-case replay still lacks required controls in every selected case, so none is recovered. This update refreshes the five-task recovery run only; other run snapshots remain historical. All 1,520 tasks and 380 branches remain required; the original 26 passing cases out of 38 remain historical results. |
| Vilar (32) | The [retained evidence release](https://github.com/m9h/GRN_ODE/releases/tag/precision-vilar-retained-20261126) preserves all 17 selected partitions and 39 complete trajectories: four diagnostics agree, including the baseline, and nine retain native mismatches despite Taylor precision convergence. [All outputs from the two latest continuation runs are now audited](docs/evidence/vilar-terminal-checkpoint-audit-20261128.json). Four newly audited attempts add 2,088 samples after 352 million integration steps and 16.09 hours of integration time, preserving every earlier sample. Partitions 8, 9, 11 and 16 now contain 14,214, 14,843, 14,327 and 13,965 of 30,001 required samples. All four remain incomplete; no new trajectory or case completes. The [checkpoint evidence supplement](https://github.com/m9h/GRN_ODE/releases/tag/precision-vilar-terminal-20261128) preserves the five output ZIPs and four direct parents with offline reproduction. Breaking validation and three paired cases remain unresolved. |
| Rohwer (35) | The [latest combined audit](docs/evidence/rohwer-new59-combined-audit-20261129.json) verifies 10,463 complete trajectories and 2,410 completed diagnostic outcomes. It adds 1,526 trajectories and 347 outcomes from 59 newly collected original outputs, preserving all 8,937 earlier trajectories and every previous branch result. The new outcomes include 327 agreements, eleven mismatches and nine integration failures. [All 59 original ZIPs match their recorded sizes and hashes](docs/evidence/rohwer-new59-download-verification-20261129.json); [all 239 earlier original ZIPs and payloads were rechecked](docs/evidence/rohwer-new59-incremental-verification-20261129.json). All 32 generation-3 first-stage outputs remain included, with 2,406 trajectories; later controls now contribute 8,057. The separate partition-23 recovery and continuations for partitions 0, 1, 2 and 44 remain included. There are no verification errors, but 9,264 required branch outcomes remain missing or incomplete. The full case replay cannot yet run; no case recovery is claimed. All 11,674 required branches, 512 later-control partitions and 123 selected cases remain in scope. |

Fuss's [complete request inventory](docs/evidence/fuss-remaining-request-inventory-20261129.json)
identifies 29 interrupted integrations and 3,422 unstarted requests among the
3,451 remaining trajectories. It preserves all 1,785 completed-array identities;
[all original partition input files verify](docs/evidence/fuss-remaining-request-inputs-20261129.json).
The serial branch schedule leaves 1,704 native requests waiting behind earlier
Radau requests. The [new request runner and collector](https://github.com/m9h/GRN_ODE/blob/57cf4c983fb60d46cda18d4e3d2c9b2a49304e64/python/results/catalog-breaking-fuss-request-scheduling-20261129/README.md)
gives each Radau request a separate job and groups native requests in batches
of at most 32. Its [215-test local gate passes](docs/evidence/fuss-request-collector-readiness-20261130.json).
Artifact collection and complete-case assembly now preserve the original arrays,
reject unbound or interrupted outputs, and use the unchanged branch and case
auditors. A [single 33-request pilot](https://github.com/m9h/GRN_ODE/actions/runs/46343854645)
has [passed its 215-test Linux gate](docs/evidence/fuss-request-pilot-linux-gate-20261130.json).
Both pilot jobs have finished successfully; their actual trajectory outputs still
require collection and verification. The other 1,799 scheduled jobs have not been submitted.

Marhl's [subsequent task-35 continuation audit](docs/evidence/marhl-task35-checkpoint-audit-20261129.json)
adds 18,900 checkpoint samples, preserving all 59,500 earlier observations bit
for bit. The four-hour attempt reaches model time 784 of 2,210, with 78,400 of
221,001 required samples saved. [Replaying all twelve selected cases](docs/evidence/marhl-task35-case-replay-20261129.json)
leaves their results unchanged: 310 complete trajectories, 34 agreeing branches,
and no newly recovered case. All 456 original and ancestor archives are retained.

A separate [five-task Marhl recovery](docs/evidence/marhl-failed-preparation-recovery-20261129.json)
addresses original jobs that failed during metadata lookup before simulation.
The [published implementation](https://github.com/m9h/GRN_ODE/blob/33c3c1d068e36b57b7d9070ebc5957b1faa7baac/python/results/catalog-breaking-marhl-failed-output-20261129/README.md)
passes 113 distinct focused local tests and preserves all 315 completed
trajectories and 35 branch reports in a fresh compatibility audit. Its
[single accepted workflow](https://github.com/m9h/GRN_ODE/actions/runs/46219982679)
has passed its [347-test Linux gate](docs/evidence/marhl-failed-preparation-linux-gate-20261129.json).
All five actual recovery jobs are bound into the full selection, with the other
1,515 task rows unchanged. The [five recovery outputs are now audited](docs/evidence/marhl-five-recovery-output-audit-20261130.json):
two trajectories complete and three remain checkpointed. All previous 315 complete
arrays retain their identities, bringing coverage to **317 trajectories and 35
agreeing branches**. All twelve selected cases still lack required controls;
none is newly recovered. [The five new original ZIPs verify](docs/evidence/marhl-five-recovery-downloads-20261130.json),
and 466 original and ancestor archives are retained. Other run snapshots were
not refreshed in this five-task update; the full 1,520-task scope is unchanged.

The [Ciliberto archive-audit pilot result](docs/evidence/ciliberto-release-audit-pilot-result-20261130.json)
now verifies 108 trajectories, 27 agreeing branches and 162 passing comparisons
from original partition 1. The remote worker reconstructed its preserved archive
and checked the full numerical arrays; the local result verifier checks the
reported audit's source, inputs, hashes and complete branch inventory. This is
not a second local numerical replay or a new case recovery. The
[next 65 original-partition audits are accepted once](docs/evidence/ciliberto-release-audit-next65-20261130.json)
and perform no new integration. Their [matching Linux gate passes all 198 tests](docs/evidence/ciliberto-release-audit-65-linux-gate-20261130.json),
reproduces the full scope and binds all 65 actual jobs; all were queued at capture.
All 256 partitions and the full 74-case replay remain required.

Rohwer's [next five original outputs](docs/evidence/rohwer-next5-incremental-audit-20261129.json)
add 100 independently validated trajectories and 22 agreeing diagnostics across
132 passing comparisons. [Their original ZIPs verify](docs/evidence/rohwer-next5-download-verification-20261129.json),
and [all 298 earlier original archives and payloads were rechecked](docs/evidence/rohwer-next5-prior-evidence-verification-20261129.json).
Combining this nonoverlapping addition with the preceding full audit gives
10,563 trajectories and 2,432 completed diagnostic outcomes, with 9,242 branch
outcomes still missing or incomplete. The combined numerical audit and case
replay were not rerun for this addition; no case recovery is claimed.

Our active goal extends the kinetics and memory computations to all **35
BioModels** in the source study, with independent validation. Baseline kinetics
now pass independent comparisons for all 35: RoadRunner versus COPASI for 34,
and two delay-equation solvers for the delayed circadian-clock model. See the
[catalog results and model descriptions](https://github.com/m9h/GRN_ODE/blob/python-memory-replication/python/CATALOG_VALIDATION.md).
[Single-input retention](https://github.com/m9h/GRN_ODE/blob/python-memory-replication/python/CATALOG_MEMORY.md)
now covers all 35 models: 538 stimulation cases pass independent numerical
comparisons, with below-resolution response labels explicitly unresolved.
[Repeated stimulation](https://github.com/m9h/GRN_ODE/blob/4108edeca8b2d6d5e454167454a8826319ff6046/python/CATALOG_REPEATED.md)
also passes all 538 cases on macOS and Linux. The JAX catalog audit validates
32 baselines and explicitly identifies three unsupported models. The
[paired screen](https://github.com/m9h/GRN_ODE/blob/4108edeca8b2d6d5e454167454a8826319ff6046/python/CATALOG_PAIRED.md)
has evaluated all 4,208 cases: the original run records 4,166 passes and 42
failures. Separate François, Vilar, Rohwer and
[Marhl recoveries](https://github.com/m9h/GRN_ODE/blob/f8d4e26e62c6fd940f6e940c1c0d9b3439100622/python/results/catalog-paired-marhl-case-recovery/README.md)
bring combined validation to **4,205/4,208 cases**, with complete passing
inventories in 34 models. Three Vilar cases remain unresolved. Marhl's full
case audit uses independent high-precision Taylor implementations; its native
solver disagreements remain documented.
As of **18 November 2026 UTC**, the conditional breaking screen has
[complete initial-case inventories for 34 models and passing whole-model audits for 26](https://github.com/m9h/GRN_ODE/blob/f45fed315f63c19f66690dffe676caf1681fe011/python/results/catalog-breaking-celliere29-20261116/README.md).
The [complete Ueda recovery](https://github.com/m9h/GRN_ODE/blob/649df7f5e8f89563078b4349275e60331193d57a/python/results/catalog-breaking-ueda-complete-20261121/README.md)
now raises the passing whole-model count to **27**: all 302 Ueda cases validate,
combining 298 original passes with four complete-control recoveries.
The [complete Cellière TGF-β audit](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-celliere-20261116)
passes all 1,088 cases and 34,816 conditional trials; its sixteen original
evidence packages reproduce the audit from fresh extraction.
New audits pass all 624 Edelstein species-model cases and all 398 Markevich
cases. François, Vilar and Rohwer have also finished their initial inventories,
with failures retained. Tyson's [historical evidence gap](docs/evidence/tyson-completion-and-evidence-gap-20261123.json)
is now resolved: partitions 0–13 were recomputed with unchanged numerical code,
requests and environment, then combined with the two preserved original
partitions. The [complete 58-case audit](docs/evidence/tyson-full-inventory-audit-20261126.json)
reproduces 55 passes and three failures, with no unresolved conditional decisions.
All sixteen original ZIPs are in the [complete Tyson release](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-tyson-complete-20261126),
and a fresh download reproduces the same audit. The evidence contains saved
solver comparisons and response-window summaries, not full raw trajectories.
This restores all-35 initial inventory coverage while preserving the three
failed Tyson cases; the whole-model passing count remains 27.
The [complete separate François Linux inventory](docs/evidence/francois-linux-inventory-20261120.json)
now covers all 118 cases: 80 pass and 38 retain numerical failures. All sixteen
original ZIPs and all 4,121 partition-local branch records verify; six conditional
decisions remain unresolved. This adds no passing whole-model audit.
The [earlier evidence release](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-coverage-20261116)
preserves 64 original Linux artifacts and three complete local model reports;
fresh extractions reproduce all five package audits. Four passing models have
no eligible breaking cases, so this status is not evidence of learning.
The completed [Fuss pilot](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-fuss-radau-20261116)
and [Marhl breaking diagnostic](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-marhl-breaking-radau-20261116)
publish 132 full trajectories with checksums and reproducible array audits.
Fuss confirms its three selected branches; Marhl confirms only 3/30 records
(two distinct specifications). Neither result recovers a complete case.
The [complete Marhl recovery inventory](https://github.com/m9h/GRN_ODE/blob/7dd0beeac23571795e277770623f13b70f3766a7/python/results/catalog-breaking-marhl-full-controls-20261118/README.md)
now identifies all 380 trajectories needed for its twelve failed cases,
including 88 potential controls never reached by the original conditional
search. It reproduces the original evidence and passes 66 targeted tests;
Linux validation has also passed; no new integrations or case recoveries are claimed.
The [full Fuss execution plan](https://github.com/m9h/GRN_ODE/blob/4c0f97adcf1e54019792f5eaf57963efb62cedf1/python/results/catalog-breaking-fuss-full-case-plan-20261116/README.md)
requires all 18 failed cases and 1,309 control trajectories, with 5,236 COPASI/Radau
integrations in 32 fixed partitions. The [latest complete checkpoint collection](https://github.com/m9h/GRN_ODE/blob/80fec615376378c01f674ea597bea3cc41834a7f/python/results/catalog-breaking-fuss-full-case-plan-20261116/COLLECTION.md)
verifies 528 completed arrays, including all 274 earlier arrays unchanged.
Its 112 complete branches pass all 672 pairwise comparisons, including the
untreated baseline. All partitions still need work and
[continue from those checkpoints](https://github.com/m9h/GRN_ODE/actions/runs/44385665111).
The [first fourteen audited continuation checkpoints](docs/evidence/fuss-checkpoint-progress-20261119.json)
contain 359 complete arrays: all 253 parent arrays in those same partitions
remain byte-identical, and 106 are newly completed. Their 82 completed branches
pass all 492 comparisons. These are partial-run counts; the other eighteen
partitions remain required. No additional Fuss case recovery is claimed.
The [complete Ciliberto case audit](https://github.com/m9h/GRN_ODE/blob/8ab39fd55fe4252e7cc87d41e66b33f391b4dfcf/python/results/catalog-breaking-ciliberto-case-recovery-20261118/COMPLETED_AUDIT.md)
now recovers both selected cases from all 215 branches and 860 saved trajectories,
including the untreated baseline. The [complete evidence release](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-ciliberto-cases-20261118)
preserves the original data and all replacement ZIPs. A fresh download reproduces
the full case audit. This does not change the separate 548/622 whole-model result.
The new [complete Ciliberto failure inventory](https://github.com/m9h/GRN_ODE/blob/de23184d6149473a6ce4533f72ea8d32cc337085/python/results/catalog-breaking-ciliberto-full-inventory-20261118/README.md)
covers all 74 failed cases and includes 200 potential control branches missing
from the original paths. After re-auditing the 215 published branches, 7,119
branches remain selected for computation. The first
[260-branch diagnostic run](https://github.com/m9h/GRN_ODE/actions/runs/44407336593)
has passed Linux validation, with 1,040 complete trajectories requested.
All 85 targeted local execution/inventory/audit tests pass. The later 6,859
controls and full 74-case audit remain required; coverage is unchanged.
The [fixed-run collection guide](https://github.com/m9h/GRN_ODE/blob/3d633d2f0b91c94cb947042032dc25224947322f/python/results/catalog-breaking-ciliberto-full-diagnostics-20261118/COLLECTION.md)
now covers all 260 diagnostics, including interrupted checkpoints and retained
solver failures. Its 43 collector tests and 90 combined targeted tests pass
locally; Linux validation has passed. These are validation results, with no new
numerical coverage claimed.
The [full-control input adapter](https://github.com/m9h/GRN_ODE/blob/6dd9bd20b2b03620373f86277de0c0657c04b1e4/python/results/catalog-breaking-ciliberto-full-controls-20261118/README.md)
now preserves all 74 original case records and 7,666 original branch records,
while marking the 200 unsaved potential controls explicitly. All 58 targeted
tests pass. A fresh download of the [input release](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-ciliberto-full-controls-20261118)
reproduces complete input validation. The later control computations and
full-array case audit remain required.
The [complete later-control run](https://github.com/m9h/GRN_ODE/actions/runs/44412503884)
has passed Linux validation: all 6,859 remaining controls, including
the 200 generated continuations, are assigned to 256 fixed partitions for 27,436
requested trajectories. The [runner and independent branch audit](https://github.com/m9h/GRN_ODE/blob/05232fa83c4be917455dc2d143a11253cb7773e6/python/results/catalog-breaking-ciliberto-later-controls-20261118/README.md)
pass 96 targeted tests and the real input/runtime check. Original numerical code,
thresholds and case scoring are unchanged; whole-case recovery remains unproven.
The [later-control collector](https://github.com/m9h/GRN_ODE/blob/f34fcc07086734db2d1f193acaea6549784c7211/python/results/catalog-breaking-ciliberto-later-controls-20261118/COLLECTION.md) now verifies fixed job identities, original
ZIPs and saved arrays across all 256 partitions. Its 39 new checks and 117
combined targeted tests pass locally; Linux validation has passed. Interrupted
work and numerical failures remain explicit, and the full 74-case replay is
still required.
The [complete 74-case auditor](https://github.com/m9h/GRN_ODE/blob/9e9b96994278cc50713738c3b43618c5d1f4422c/python/results/catalog-breaking-ciliberto-full-case-audit-20261118/README.md) is now implemented and passes 137 targeted
tests. It rechecks original artifacts and arrays before replaying the unchanged
case mathematics across all 7,334 branches. Its real-data check verifies all
215 published branches and 860 trajectories and reproduces the two existing
case results exactly. With the new stages pending, it correctly keeps 7,119
branches outstanding and makes no new recovery claim.
Earlier audits pass all 216 Leloup cases, 728 Martins cases and 112 Hoefnagel
cases. The [De Caluwe clock](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-decaluwe20-20261114)
passes all 484 cases and 18,579 branches. Downloadable evidence accompanies the
[Leloup, Ciliberto and Martins audits](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-breaking-12-28-31-20261113)
and the [Hoefnagel](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-hoefnagel-20261113)
and [Ueda audits](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-ueda-20261113).
See the
[scope and status](docs/figure-guide.md#where-the-35-model-kinetics-project-fits).

No local numerical workers have been resumed. Ueda's
[cloud continuation](https://github.com/m9h/GRN_ODE/actions/runs/44393623529) has
finished all 32 fixed partitions. The [complete model accounting](docs/evidence/ueda-complete-model-20261121.json)
combines all 153 new branches with preserved evidence, verifying 323 branches,
1,292 full trajectories and 1,938 passing comparisons. The untreated baseline
passes, all four selected cases recover, and both conditional searches match
the original paths. A fresh audit of the published original evidence reproduces
the earlier 298/302 result; together the results validate **302/302 cases**.
No previously passing branch is flagged for revalidation. The
[complete evidence release](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-ueda-complete-20261121)
now preserves all 32 original cloud ZIPs and the original 302-case archive.
All 35 release assets, including the manifest and checksum list, match their
[verified sizes and server checksums](docs/evidence/ueda-evidence-release-20261121.json).
The [offline reproduction guide](https://github.com/m9h/GRN_ODE/blob/70d57e0fe672485a9ae9274c7494fdecfaa21ad7/python/results/catalog-breaking-ueda-complete-20261121/REPRODUCE.md)
uses this release and the preserved inputs below. Recovery evidence contains
full arrays; the original 298 passes are reaudited from saved comparison
records and window summaries.
The [collection guide](https://github.com/m9h/GRN_ODE/blob/0c3c315dd34391abd4c38bfe93a358e78779451e/python/results/catalog-breaking-ueda-continuation-20261118/COLLECTION.md)
explains fixed job selection, artifact checks and the complete-case audit.
The [preserved evidence release](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-ueda-preservation-20261118)
contains all 787 available snapshot files and the original diagnostic archive.
A fresh download verifies all 628 preserved arrays and reproduces the complete
preparation audit, import restoration proof and continuation plan byte for byte.
Its [uv reproduction guide](https://github.com/m9h/GRN_ODE/blob/07568199b113fee32f99d3feefed38e6d845b01c/python/results/catalog-breaking-ueda-continuation-20261118/RELEASE.md)
requires no new ODE integrations; the complete recovery above builds on these
preserved inputs.
The [current execution table](FORKS.md#current-execution) records the latest
verified evidence and cloud continuations. Tyson's initial inventory is restored
and published. The [latest Vilar checkpoint audit](docs/evidence/vilar-checkpoint-progress-20261126.json)
adds 510–516 samples per unfinished partition with every earlier sample preserved
bit-for-bit. The [retained Vilar release](https://github.com/m9h/GRN_ODE/releases/tag/precision-vilar-retained-20261126)
now preserves the full seventeen-partition selection and its ancestors; fresh
downloads reproduce all thirteen complete diagnostics and retain the four
unfinished checkpoints. The legacy and segment-checkpoint source versions are
both pinned explicitly. No local numerical worker has been resumed.

The [21 November Fuss snapshot](docs/evidence/fuss-checkpoint-audit-20261121.json)
checks all 31 available original ZIPs and 1,016 complete trajectories. All
760 parent trajectories remain unchanged, with 256 new ones; 234 complete
branches pass all 1,404 comparisons. Partition 11 lost its hosted runner's
connection and produced no artifact. Its older retained checkpoint has been
reaudited separately, preserving 34 trajectories. The
[two new continuation scopes](docs/evidence/fuss-continuations-20261121.json)
cover all 32 original partitions exactly once, using the appropriate verified
parent for each. [Both gates passed and all 32 actual jobs are bound](docs/evidence/fuss-job-bindings-20261123.json).
Those runs subsequently finished; the current audit and continuation state are in the table above.
No complete case or whole-model recovery is claimed.

The [new cloud collection record](docs/evidence/cloud-collection-20261119.json)
binds all 864 computation jobs across the Ueda, Ciliberto and Rohwer stages to
their original plans, attempts and source revisions. The [19 November array audits](docs/evidence/cloud-progress-20261119-evening.json)
verify 60 Ciliberto diagnostic branches (240 arrays), its first 81 later controls
(324 arrays), and ten Ueda continuation branches (40 arrays). All 906 pairwise
comparisons pass over the complete original grids. The remaining 200 Ciliberto
diagnostics and 6,778 later controls still require verification. The subsequent
[complete Ueda audit](docs/evidence/ueda-complete-model-20261121.json) now recovers
all four selected cases and adds one passing whole-model audit. Ciliberto's
[complete first diagnostic collection](docs/evidence/ciliberto-first-complete-20261121.json)
now verifies all 32 original archives and all 1,040 trajectories. Of 260 branches,
257 pass and three retain numerical mismatches; 1,553 of 1,560 pairwise
comparisons pass. The failures remain in the result. Later controls and the
full case replay are still required, so this adds no recovered Ciliberto case.

The [complete Fuss continuation checkpoint audit](docs/evidence/fuss-complete-checkpoint-20261119.json)
now verifies all 32 original ZIPs, totalling 6.61 GB, and 794 complete arrays.
All 528 parent arrays remain byte-identical, with 266 additional arrays. Its
180 complete branches pass all 1,080 comparisons. Every partition still needs
continuation; the [next complete continuation](https://github.com/m9h/GRN_ODE/actions/runs/44657363724)
has all [32 actual computation jobs bound to the fixed plan](docs/evidence/continuation-bindings-20261120.json)
and resumes from these verified parent checkpoints. The full 1,309-branch,
eighteen-case scope remains required.

Marhl now has an [exact mpmath checkpoint adapter](https://github.com/m9h/GRN_ODE/blob/8888e2bd03bba4f9010a288e9b355c2c7c2316c1/python/results/catalog-breaking-marhl-checkpoints-20261119/README.md)
for its long breaking protocols. It preserves internal precision across stops
and retains the original grids and resets for all 380 required trajectories.
All 122 targeted tests pass, including a clean checkout, and corrected Linux
validation has passed. The [full Marhl precision runner](https://github.com/m9h/GRN_ODE/blob/a09ed95826191b3b652a22e432b1e85212884e99/python/results/catalog-breaking-marhl-full-precision-20261119/README.md)
now fixes all 1,520 tasks: 380 original trajectories in two implementations at
128 and 192 bits. Its independent auditor checks every saved sample and all six
pairwise comparisons. Local validation passes 124 tests, with four
Heyoka-dependent checks initially reserved for Linux CI. The [published cloud
runner](https://github.com/m9h/GRN_ODE/blob/a3778b8cbb8bfdc16a9ddd4bbe84dd213fdf1022/python/results/catalog-breaking-marhl-full-precision-20261119/README.md)
adds authenticated checkpoint transfer, and its [full-precision Linux gate](https://github.com/m9h/GRN_ODE/actions/runs/44593959589)
now passes all 234 tests without skips. [All six original batches are submitted](docs/evidence/marhl-complete-execution-20261120.json),
covering the full 1,520 tasks. The [published collector and twelve-case auditor](https://github.com/m9h/GRN_ODE/blob/f95c155a968e15c30bdd39d6ac843f7b961c2930/python/results/catalog-breaking-marhl-full-precision-20261119/COLLECTION.md)
also pass all 47 Linux tests without skips. The [first full-array collection](docs/evidence/marhl-partial-array-audit-20261121.json)
preserves eighty original artifacts (695 MB): sixty contain complete trajectories
and twenty contain verified portable partial checkpoints. Five complete branches
pass all thirty pairwise comparisons on their full grids. This compares two
high-precision implementations of the Taylor method, not different integrator
families or all internal states. Exact restart-state checks remain for the
matching Linux runtime. Complete-case validation is still outstanding.
A separate inherited workflow reports source-fingerprint
errors when it applies older published-evidence checks to the new Taylor adapter;
that evidence must continue to use its original frozen source.

Rohwer's phosphotransferase model (network 35, BioModel 38) now has a fixed
[cloud diagnostic run](https://github.com/m9h/GRN_ODE/actions/runs/44401097371)
for all 750 originally failed breaking branches; Linux validation has passed.
Its [source audit and plan](https://github.com/m9h/GRN_ODE/blob/40fe82344d8dacb2d79ebdc4087ee52beb90a091/python/results/catalog-breaking-rohwer-diagnostics-20261118/README.md)
retain all 123 failed cases and their original protocols. The planned 3,000
trajectories use two Radau and two RoadRunner requests per branch. Complete
matched controls and conditional replay remain necessary before case recovery.
The [offline collection guide](https://github.com/m9h/GRN_ODE/blob/12c0693df1d68d1736b274a9364e1ef7b2533b06/python/results/catalog-breaking-rohwer-diagnostics-20261118/COLLECTION.md)
requires all 750 branches, rechecks downloaded arrays and preserves interrupted
work. All 78 combined local checks and Linux validation pass.
The [complete Rohwer input bundle](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-rohwer-full-controls-20261118) now preserves all 123 failed cases
and 11,674 required branch specifications. This includes 848 potential controls
absent from the original saved paths, marked explicitly without invented results.
The [input adapter and guide](https://github.com/m9h/GRN_ODE/blob/c5be7556d38832a88e695a3559cedee2ab139521/python/results/catalog-breaking-rohwer-full-controls-20261118/README.md) pass 70 targeted tests; a fresh download
reproduces full validation. All 10,924 additional controls now have a
[fixed execution plan](https://github.com/m9h/GRN_ODE/blob/0dc31af29f4ff9c5e0e610d7c473cc1382fb7dda/python/results/catalog-breaking-rohwer-later-controls-20261118/README.md), including the untreated baseline and
all 848 generated controls. [Batch 0](https://github.com/m9h/GRN_ODE/actions/runs/44419997278)
and [batch 1](https://github.com/m9h/GRN_ODE/actions/runs/44420020715) have passed
Linux validation: 43,696 integrations across 512 fixed partitions.
All 118 targeted local tests pass, including 53 new tests; the released inputs
and actual numerical runtime validate. Saved arrays will be independently
audited. Full 123-case replay remains required, and whole-model coverage is unchanged.
The [two-batch collector](https://github.com/m9h/GRN_ODE/blob/b1643064668f559024c11acc84c196e06b7d2526/python/results/catalog-breaking-rohwer-later-controls-20261118/COLLECTION.md) is now implemented, with 173 targeted local
checks passing. It requires all 512 partitions, preserves original ZIPs and API
snapshots, rechecks full arrays, and retains failures and unfinished work.
The earlier queued-gate checks correctly prevented premature binding; Linux
collector validation has now passed, and all 512 computation jobs are bound.
The [complete Rohwer case auditor](https://github.com/m9h/GRN_ODE/blob/602c34a0db23b2a75ee5a1a9aefe6caf8524d992/python/results/catalog-breaking-rohwer-full-case-audit-20261118/README.md) is also implemented: it requires
all 11,674 branch outcomes before replaying all 123 cases through the unchanged
rules. All 235 targeted tests pass. The real input scope verifies, while an audit
with unavailable cloud evidence correctly leaves all branches pending and recovers
zero cases. Linux validation has also passed. Actual complete-case results
remain outstanding.

The [later-control continuation code](https://github.com/m9h/GRN_ODE/blob/762d8812b516c10e90892a230a0baee3423988b6/python/results/catalog-breaking-rohwer-later-continuation-20261126/README.md)
now preserves completed trajectories and failed-attempt history while continuing
unfinished work with the frozen numerical implementation. All 323 relevant tests
pass, workflow lint passes, and real restoration checks reproduce all 74 parent
trajectories and 88 branch audits from partitions 0, 1, 2 and 44. All 29 frozen
source/dependency hashes verify. The [first four-partition run](https://github.com/m9h/GRN_ODE/actions/runs/45910304847)
is queued behind its Linux validation gate. Submissions are capped at four jobs
to avoid another large queue-expiry backlog; all 231 eligible continuations and
all 512 original partitions remain explicitly required. The collector combines
disjoint batches, keeps audited parents while children wait, and reports corrupt
replacement evidence as an error. These restoration and software checks add no
new scientific trajectories, recovered cases or whole-model passes.

The [combined generation auditor](https://github.com/m9h/GRN_ODE/blob/988d39156ee4eb758f9a788d8b84c1e235143a39/python/results/catalog-breaking-rohwer-generation-case-audit-20261126/README.md)
now connects all 750 first-stage branches to the complete case analysis: its
captured selection uses seventeen generation-3 outputs and retains fifteen
generation-2 outputs. The earlier entry point remains unchanged for the queued
later-control jobs. All 421 relevant tests pass, including checks that case
scoring is unchanged and corrupt replacement evidence cannot be hidden.
The [combined saved-array audit has finished](docs/evidence/rohwer-combined-array-audit-20261127.json)
with no evidence-verification errors: it checks 8,502 trajectories and all 5,741
branch records present in the captured outputs. Of the full 11,674 branches,
1,960 have terminal outcomes and 9,714 remain missing or incomplete, so the
123-case replay cannot yet run. The audit preserves every selected archive
checksum and previous numerical outcome. It uses the earlier 232-archive
later-control snapshot; the two subsequent outputs are audited separately.
Their 38 new arrays include eight agreeing terminal diagnostics and one failing
comparison in an unfinished branch. All earlier 6,279 later-control arrays and
their audit outcomes remain unchanged. No recovered case or model pass is claimed. Linux validation
of the new collection-only workflow is also queued; it launches no numerical
computation jobs.

Two supporting forks make the numerical work inspectable:

- [SBMLtoODEjax](https://github.com/m9h/sbmltoodejax/tree/fix-continuous-assignment-rules):
  correct assignment-rule evaluation and compare against exact solutions,
  RoadRunner and COPASI. [Contribution to FLOWERS](https://github.com/flowersteam/sbmltoodejax/pull/9).
- [Jaxkineticmodel](https://github.com/m9h/jaxkineticmodel/tree/modern-jax-validation):
  update to JAX 0.12, fix model-import issues exposed by the shared cases, and
  demonstrate batched simulation and intervention optimization with checked gradients.
  [Validation and MAPK example](https://github.com/m9h/jaxkineticmodel/blob/modern-jax-validation/validation/README.md).

The later [Regulatory Network Machine paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC12210318/)
provides a related framework for computation through network state transitions.
Constructing an RNM transition graph remains a possible extension of our work.

### 3. Logical paradoxes as dynamical systems

Start with the liar sentence represented by the revision rule

$$x_{t+1}=1-x_t,\qquad x_t\in[0,1].$$

The endpoints alternate; 0.5 is fixed. Other initial values have period two.
This simple map is not chaotic. Our [working explorer](https://github.com/m9h/paradox-dynamics)
extends it to attracting and repelling fixed points, the tent map, a Curry
variation and coupled revision rules. The notebook makes arithmetic and update
order explicit: from the requested tent-map input `0.314`, float32 reaches zero
after 24 revisions, float64 after 55, while exact rational arithmetic enters a
50-cycle. See the [project guide](docs/paradox-project.md) and
[mathematical explanations](https://github.com/m9h/paradox-dynamics/blob/main/docs/mathematics.md).

## Forks and reproducibility

[FORKS.md](FORKS.md) records all four forks and the original paradox project,
with working branches, review links and exact revisions. Some changes are on
feature branches, so use the links above rather than assuming each fork's
default branch contains them.

Kinetics status updated **2026-11-12**. The documented Jaxkineticmodel revision
passes 43 tests and its CI passes on Python 3.12 and 3.13. The GRN five-model
suite passes all 88 trajectory comparisons after the importer update; the
larger catalog's successes and unresolved cases are reported separately. These are
checks of the selected implementations and examples, not general SBML
certification or evidence for a metaphysical interpretation. Sources and scope
are linked in the [fork inventory](FORKS.md).

## Contributing to the reading group

Open an issue or pull request with a question, a corrected reference, a notebook
observation or a proposed experiment. For computational results, include the
fork revision, model, settings, seed if applicable, measurement and comparison
condition. [A discussion template](docs/discussion-guide.md#recording-a-discussion)
helps keep notes useful to the next reader.

Original material in this repository is [MIT licensed](LICENSE). Linked papers,
websites, forks and model files retain their own licenses and attribution. The
fork inventory links the relevant notices; this repository does not relicense
those materials.
