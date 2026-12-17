# November 2026 kinetics notes

This is the historical computational appendix from the [figure guide](figure-guide.md).
Its progress counts reflect the dates of those experiments. Since then the
[Tyson audit](evidence/tyson-full-inventory-audit-20261126.json) completed
the last initial inventory. The [Ciliberto replay](kinetics-validation.md#the-74-ciliberto-cases-after-all-controls-arrived)
also covered all 74 selected cases. Use the [output guide](outputs.md) and
[35-model table](model-coverage.md) for current results.

## Historical evidence and releases

**Active goal, set 8 November 2026:** complete reproducible kinetics and memory
computations for all 35 BioModels in that study, with independent numerical
validation and documented deviations. **Completed milestone:** baseline kinetics
for all 35 pass independent comparisons over 50 native time units, with 5,001
samples per model and 380 observables across the catalog. RoadRunner and COPASI
agree for 34 models; the remaining model requires a genuine delay equation,
checked with a method-of-steps solver and JiTCDDE, including step refinement.
The [catalog guide](https://github.com/m9h/GRN_ODE/blob/python-memory-replication/python/CATALOG_VALIDATION.md)
documents model biology, source files, tolerances and the delay-history assumption.

A second milestone now covers [single-input retention across all 35 models](https://github.com/m9h/GRN_ODE/blob/python-memory-replication/python/CATALOG_MEMORY.md):
538 up/down stimulation cases pass independent numerical comparisons, preserving
native events, rule variables and delay history. Time-matched controls separate
retained treatment effects from untreated drift; below-resolution labels remain
unresolved. These operational results do not by themselves identify a memory
mechanism or demonstrate associative learning.

The [JAX catalog audit](https://github.com/m9h/GRN_ODE/blob/python-memory-replication/python/CATALOG_JAX.md)
validates 32 original baselines against both reference engines; event, rate-rule
and delay models are explicit unsupported imports. This is baseline coverage,
not JAX memory-protocol validation across the entire catalog.

The [repeated-stimulation screen](https://github.com/m9h/GRN_ODE/blob/4108edeca8b2d6d5e454167454a8826319ff6046/python/CATALOG_REPEATED.md)
now also passes all 538 cases across all 35 models on macOS and Linux, with same-time isolated-pulse
controls and agreement on every controlled pulse classification. Raw MATLAB
labels and negative or unresolved responses remain separately visible.

The [paired-learning screen](https://github.com/m9h/GRN_ODE/blob/4108edeca8b2d6d5e454167454a8826319ff6046/python/CATALOG_PAIRED.md)
has evaluated all 4,208 ordered input pairs and 22,578 distinct branches,
comparing four training histories with shams and ordinary/delayed cues.
**The original run records 4,166 passes and 42 failures.** All original
results and the complete coverage audit are published; failed integrations
and trajectory mismatches remain explicit. A separate
[complete François recovery](https://github.com/m9h/GRN_ODE/blob/650c3f71b76a0446552d6b7e84944e2602536950/python/results/catalog-paired-francois-full-recovery/audit.json)
now passes all 44 cases and 275 branches for that model. Subsequent Vilar,
[Rohwer](https://github.com/m9h/GRN_ODE/blob/e5ff9bb131b3a815feb584793b9f68dda53ce7a7/python/results/catalog-paired-scipy-rohwer-cases/audit.json) and
[complete Marhl recovery](https://github.com/m9h/GRN_ODE/blob/f8d4e26e62c6fd940f6e940c1c0d9b3439100622/python/results/catalog-paired-marhl-case-recovery/README.md)
bring combined validation to **4,205/4,208 cases, with 34 fully passing models**;
three Vilar cases remain unresolved. Marhl's audit checks all 18 required
trajectories across its two unresolved cases, using independent Heyoka and
mpmath implementations at two precisions. Both use Taylor methods; native
RoadRunner disagreements remain explicit. Original results stay separate from
these later recoveries.

The [completed Vilar control batch](https://github.com/m9h/GRN_ODE/blob/2e32e584971d0b25ee2b747a986d94ba28b9ceb0/python/results/catalog-paired-vilar-controls-complete-20261114/README.md)
passes all 23 additional controls. Combined evidence covers 26 of the 32
trajectories needed for its three remaining cases; six are missing, and three
completed stimulated trajectories still disagree with RoadRunner. This does
not increase the validated-case count. It illustrates why a result about
learning or memory needs the complete intervention and control comparison,
alongside numerical checks of every trajectory.

A separate [18 November Vilar precision diagnostic](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-vilar-partition6-20261118)
publishes one complete branch whose 128- and 192-bit Taylor runs agree at every
saved observation while both disagree with RoadRunner beyond the fixed tolerance.
Fresh download reproduces that finding. Precision convergence and agreement
between implementations are distinct checks; neither substitutes for all the
controls needed to classify a memory case.

The Marhl examples also separate numerical success from interpretation. The
`CaM`-up/`CaER`-down case has a joint-exposure candidate response, whereas
`Ca_cyt`-up/`CaER`-down has cue responses without joint specificity. Both pass
the numerical audit. The [full evidence release](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-marhl-paired-recovery-20261114)
includes all controls and the mathematical definitions.

The [three-trial breaking screen](https://github.com/m9h/GRN_ODE/blob/6cf3cdcfe3bd04d677c2fbedfb3d30ce3e1bbe2d/python/CATALOG_BREAKING.md)
uses eight control arms and records explicit differences between the MATLAB
code and the paper's prose. As of 21 November 2026 UTC, published terminal
reports cover **34 distinct models; 27 have passing whole-model numerical audits**.
The earlier [all-35 evidence index](https://github.com/m9h/GRN_ODE/blob/f45fed315f63c19f66690dffe676caf1681fe011/python/results/catalog-breaking-celliere29-20261116/README.md)
lists the first 26 passing models; the complete Ueda recovery below adds the
twenty-seventh. Four passing models
have no eligible breaking cases under the stated selection rule; that status
does not demonstrate a learning response.
The [De Caluwe circadian-clock audit](https://github.com/m9h/GRN_ODE/blob/6cf3cdcfe3bd04d677c2fbedfb3d30ce3e1bbe2d/python/results/catalog-breaking-decaluwe20-local-20261114/README.md)
passes all 484 cases, 4,704 conditional trials and 18,579 distinct branches.
It verifies complete conditional coverage and recorded cross-engine comparisons,
then recomputes classifications from saved window summaries; it does not
independently recompute pointwise errors from raw arrays.
Network 1, the Edelstein acetylcholine-receptor model, passes all 528 initial
cases and 9,452 conditional trials.
Network 34, the Marwan regulatory-hierarchy model, passes all 360 initial cases
and 3,254 conditional trials. Of its 6,509 response-trials, 6,397 have no
resolved history effect at rechallenge and 21 meet the controlled
half-restoration criterion. Successful integration does not imply that each
intervention demonstrates memory. The conditional trials reuse species and
histories, so they are not independent samples of a population.

The [Cellière TGF-β model](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-celliere-20261116)
now passes all 1,088 cases and 34,816 conditional trials. Of 297,063
response-trials, 178,088 show no resolved history effect, 20,796 meet the
controlled half-restoration criterion and 6,964 reverse the history effect.
Its CoSmad example and control equations are explained in the linked report.
The sixteen original evidence packages reproduce the full audit from a fresh
extraction; the original producers saved comparison records and window
summaries rather than full trajectory arrays.

Tyson (network 5) is the only unfinished initial inventory. The
[earlier evidence release](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-coverage-20261116)
validates all 624 Edelstein species-model cases and 398 Markevich cases. It also
preserves completed François, Vilar and Rohwer inventories with numerical
failures and unresolved conditional decisions. All five evidence packages
reproduce their full audits from fresh extractions; completed initial
inventories are not automatically validated conditional searches.
Earlier complete audits pass all 216 Leloup cases,
728 Martins cases and 112 Hoefnagel cases. Their evidence is available in the
[three-model release](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-breaking-12-28-31-20261113)
and [Hoefnagel release](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-hoefnagel-20261113).
Ueda's original [complete search](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-ueda-20261113)
passes 298/302 cases, with four numerical failures and no unresolved conditional
decisions. Its subsequent [full-array diagnostic](https://github.com/m9h/GRN_ODE/blob/ede1a69d3ea29c4388bb152704255370a57023ca/python/results/catalog-breaking-scipy-ueda11/README.md)
confirms all 24 previously mismatched trajectories with Radau and RoadRunner,
including a refinement of each. Complete-case validation requires
323 trajectories: 298 original case trajectories, 24 later candidates not
reached by the original search, and the untreated control. The
[completed control audit](https://github.com/m9h/GRN_ODE/blob/649df7f5e8f89563078b4349275e60331193d57a/python/results/catalog-breaking-ueda-complete-20261121/README.md)
now validates all 323 branches, 1,292 full trajectories and 1,938 comparisons.
All four cases recover with matching conditional paths, giving a combined
**302/302 validated cases** and raising the whole-model passing count to 27.
The [complete evidence release](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-ueda-complete-20261121)
now provides every original cloud ZIP and the offline reproduction procedure,
with the preservation release as a pinned dependency. Recovery evidence
contains full trajectories; original passing cases are reaudited from saved
comparisons and window summaries. This shows why changing a
numerical method requires checking the conditional search again: changed
responses can select different later trials.

Two additional releases make the numerical limits inspectable. The
[Fuss pilot](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-fuss-radau-20261116)
confirms three predeclared branches with COPASI and Radau, including a
refinement of each. All 12 complete trajectories are available, but these are
only 3/330 originally unresolved branch records. The
[Marhl breaking diagnostic](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-marhl-breaking-radau-20261116)
includes all 120 trajectories for its 30 failed branch records; only three
records pass every comparison, representing two distinct specifications because
one control is duplicated. All five saved audits reproduce byte-for-byte from
fresh archive extractions in a clean uv environment. Neither result recovers a
complete case. For the paper's argument, this separates a candidate history
effect from a numerically validated demonstration under the full control set.

Reduced Goldbeter, Fuss, François, Ciliberto, Marhl, Vilar and Rohwer retain
unresolved numerical failures; Tyson also has an unfinished initial inventory.
Finished initial-case coverage does not imply full validation. Ciliberto's full search
passes 548/622 cases, retaining 74 failures and 89 unresolved conditional
decisions. Complete arrays for ten selected Ciliberto branches remain available
in the earlier [validation release](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-validation-20261112).
The selected-case [Ciliberto computation](https://github.com/m9h/GRN_ODE/blob/a0ea22a0b7c24cee52bec3e5bab7f5bd3d602e93/python/CATALOG_BREAKING.md#ciliberto-partition-zero-refinement)
includes every control and possible continuation for two unresolved cases:
214 distinct reset schedules plus the untreated baseline. Its independent
auditor reconstructs conditional trials and controlled classifications
from the full arrays. Selected-case recovery cannot establish whole-model
validation. A [fresh evidence check on 18 November](https://github.com/m9h/GRN_ODE/blob/843fbd136ce0301f475818524ae9c7d3e2280819/python/results/catalog-breaking-ciliberto-case-recovery-20261118/README.md)
found missing files in the completed local computation. The surviving data have
been preserved, one branch restored exactly from the published release, and
18 affected branches recomputed in the cloud. The
[completed independent audit](https://github.com/m9h/GRN_ODE/blob/8ab39fd55fe4252e7cc87d41e66b33f391b4dfcf/python/results/catalog-breaking-ciliberto-case-recovery-20261118/COMPLETED_AUDIT.md)
now recovers both selected cases from all 215 branches and 860 full trajectories,
including the untreated baseline. The separate 548/622 whole-model result is
unchanged. The [complete trajectory release](https://github.com/m9h/GRN_ODE/releases/tag/kinetics-ciliberto-cases-20261118)
now reproduces the full audit from fresh downloads.
This distinction matters:
agreement on an isolated stimulated trajectory cannot establish that the
response depends on prior experience; the corresponding controls are needed.
Complete validated protocol coverage is needed before comparing
the study's population frequencies. The original random-network comparisons
are a further part of the evidence concerning capacities without specific
selection.

The [Vilar intervention diagnostic](https://github.com/m9h/GRN_ODE/blob/30eb1e29442748c4fcf443777841537b71e5e8d9/python/results/catalog-breaking-vilar-short-output-logged-20261113/README.md)
adds a mathematical interpretation check. The unforced model conserves
`DA + DAp` and `DR + DRp`, but repeatedly resetting only one species can change
those totals. Persistent responses can therefore reflect material added by
the protocol. A separate experiment preserving the pools would help distinguish
that explanation; it would be an additional control, not a replacement for
the original replication. The diagnostic retains its numerical failures.
