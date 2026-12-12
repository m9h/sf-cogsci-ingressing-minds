# What the 35 models actually show

**34 of 35 models** have at least one response that meets the matched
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
$|S-C| \leq 2(10^{-7} + 2 \times 10^{-5} \max(|S|, |C|))$.

A retained response can reflect a persistent concentration change or a shift in
the phase of an oscillation. This screen alone cannot establish associative
learning. The [plots and sham control](outputs.md) illustrate why.

| Result across 4,680 response assessments | Count |
|---|---:|
| Met the matched retention criterion | 1,051 |
| Resolved, did not meet the criterion | 1,908 |
| Training effect too small to classify | 1,721 |

A single input can affect many measured responses. Of 538 input cases,
276 have at least one unresolved response. The 26 zero-baseline cases
account for 208 of those unresolved assessments. The observations share models,
inputs and parameters and should not be treated as independent samples of biology.

## Coverage by model

All 35 untreated baselines passed independent comparisons across 380
observable series. Model 14 uses two delay-equation solvers. The other 34 use
RoadRunner and COPASI. A JAX check is separate and covers 32 models.

**Inputs** counts cases passing each of the single-input and repeated-input
screens. **Responses** lists retained / resolved without retention / unresolved
in the single-input screen. **Paired** lists numerical passes / cases after
recovery. **Intervention** gives the numerical audit outcome and the number of
initial cases. An open audit can reflect a persistent disagreement, missing
controls, or both. Model links point to the exact SBML files used.

| # | Model and SBML | Inputs | Responses | Paired | Intervention | JAX |
|---:|---|---:|---:|---:|---|---|
| 1 | [Edelstein1996 - EPSP ACh event](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000001.xml) | 24 | 32 / 22 / 210 | 197/197 | Pass (528) | Unsupported |
| 2 | [Edelstein1996 - EPSP ACh species](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000002.xml) | 26 | 44 / 25 / 243 | 212/212 | Pass (624) | Pass |
| 3 | [Goldbeter1991 - Min Mit Oscil](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000003.xml) | 6 | 6 / 6 / 0 | No cases | Open (8) | Pass |
| 4 | [Goldbeter1991 - Min Mit Oscil, Expl Inact](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000004.xml) | 10 | 25 / 15 / 0 | 30/30 | Pass (54) | Pass |
| 5 | [Tyson1991 - Cell Cycle 6 var](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000005.xml) | 12 | 13 / 37 / 10 | 58/58 | Open (58) | Pass |
| 6 | [Tyson1991 - Cell Cycle 2 var](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000006.xml) | 4 | 1 / 3 / 0 | No cases | No candidates | Unsupported |
| 7 | [Kholodenko2000 - Ultrasensitivity and negative feedback bring oscillations in MAPK cascade](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000010.xml) | 16 | 7 / 105 / 0 | 27/27 | Pass (220) | Pass |
| 8 | [Fuss2006 MitoticActivation](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000069.xml) | 20 | 59 / 58 / 63 | 215/215 | Open (332) | Pass |
| 9 | [Goldbeter1995 CircClock](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000016.xml) | 10 | 21 / 19 / 0 | 24/24 | Pass (66) | Pass |
| 10 | [Hoefnagel2002 PyruvateBranches](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000017.xml) | 22 | 33 / 171 / 16 | 262/262 | Pass (112) | Pass |
| 11 | [Ueda2001 CircClock](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000022.xml) | 20 | 66 / 114 / 0 | 211/211 | Pass (302) | Pass |
| 12 | [Leloup1999 CircClock](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000021.xml) | 20 | 91 / 89 / 0 | 200/200 | Pass (216) | Pass |
| 13 | [Rohwer2001 Sucrose](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000023.xml) | 10 | 4 / 36 / 0 | 20/20 | Pass (78) | Pass |
| 14 | [Scheper1999 CircClock](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000024.xml) | 4 | 1 / 3 / 0 | No cases | No candidates | Unsupported |
| 15 | [Markevich2004 MAPK orderedElementary](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000026.xml) | 22 | 88 / 132 / 0 | 312/312 | Pass (398) | Pass |
| 16 | [Markevich2004 - MAPK double phosphorylation, ordered Michaelis-Menton](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000027.xml) | 6 | 4 / 7 / 1 | 4/4 | Pass (8) | Pass |
| 17 | [Cao2008 - Network of a toggle switch](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000483.xml) | 16 | 0 / 0 / 112 | No cases | No candidates | Pass |
| 18 | [Markevich2004 MAPK phosphoRandomMM](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000029.xml) | 8 | 2 / 22 / 0 | 8/8 | Pass (40) | Pass |
| 19 | [Markevich2004 MAPK orderedMM2kinases](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000031.xml) | 6 | 6 / 6 / 0 | 2/2 | Pass (14) | Pass |
| 20 | [DeCaluwe2016 - Circadian Clock](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000631.xml) | 24 | 13 / 155 / 96 | 276/276 | Pass (484) | Pass |
| 21 | [Chickarmane2006 - Stem cell switch reversible](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000203.xml) | 10 | 2 / 27 / 11 | 30/30 | Pass (24) | Pass |
| 22 | [Chickarmane2006 - Stem cell switch irreversible](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000204.xml) | 10 | 5 / 27 / 8 | 30/30 | Pass (30) | Pass |
| 23 | [Chickarmane2008 - Stem cell lineage determination](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000209.xml) | 16 | 11 / 47 / 54 | 96/96 | Pass (32) | Pass |
| 24 | [Chickarmane2008 - Stem cell lineage - NANOG GATA-6 switch](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000210.xml) | 16 | 7 / 44 / 61 | 62/62 | Pass (138) | Pass |
| 25 | [François2005 - Mixed Feedback Loop (two-gene network)](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000539.xml) | 12 | 14 / 28 / 18 | 44/44 | Open (118) | Pass |
| 26 | [Muller2008 - Simplified MAPK activation Dynamics (Model B)](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000664.xml) | 12 | 2 / 30 / 28 | 43/43 | Pass (118) | Pass |
| 27 | [Goldbeter2007 Somitogenesis Switch](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000275.xml) | 8 | 10 / 14 / 0 | 14/14 | Pass (22) | Pass |
| 28 | [Ciliberto2003 - CyclinE / Cdk2 timer in the cell cycle of Xenopus laevis embryo](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000697.xml) | 26 | 71 / 134 / 107 | 326/326 | Open (622) | Pass |
| 29 | [Cellière2011 - Plasticity of TGF-β Signalling](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000600.xml) | 34 | 87 / 194 / 263 | 398/398 | Pass (1,088) | Pass |
| 30 | [Marhl2000 CaOscillations](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000039.xml) | 10 | 19 / 21 / 0 | 26/26 | Open (38) | Pass |
| 31 | [Martins2003 AmadoriDegradation](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000050.xml) | 28 | 32 / 87 / 245 | 259/259 | Pass (728) | Pass |
| 32 | [Vilar2002 Oscillator](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000035.xml) | 18 | 62 / 82 / 0 | 139/142 | Open (204) | Pass |
| 33 | [Tyson1999 CircClock](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000036.xml) | 4 | 1 / 3 / 0 | No cases | No candidates | Pass |
| 34 | [Marwan2003 - Genetics, regulatory hierarchy between genes](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000037.xml) | 22 | 13 / 32 / 175 | 231/231 | Pass (360) | Pass |
| 35 | [Rohwer2000 Phosphotransferase System](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/models/BIOMD0000000038.xml) | 26 | 199 / 113 / 0 | 449/449 | Open (260) | Pass |

## How to interpret the gaps

- The intervention inventory contains 7,324 initial cases. The published
  27/35 passing audits include 4 models with no eligible initial cases.
  Among the 31 models with candidates, 23 pass the complete audit.
  Neither fraction measures how often a memory was disrupted.
- Paired stimulation originally passed 4,166 of 4,208 cases. The
  François, Marhl, Vilar and Rohwer reports bring this to 4,205.
  Only 30 models contributed paired cases, and 29 of them passed all their
  paired comparisons. The three
  unresolved Vilar pairs are `DAp__up--DR__up`, `DAp__up--DRp__up`, `DAp__up--MR__up`. The suffixes `up` and `down` specify stimulus directions.
- In the JAX implementation tested here, model 1 requires SBML events, model 6
  uses rules outside the supported subset and model 14 requires delayed state.
  All three have passing independent baseline comparisons.
- Goldbeter model 3 has two mathematical inputs that drive fractions above one.
  See the [model-domain discussion](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/CATALOG_BREAKING.md#a-domain-limit-exposed-by-the-goldbeter-model)
  before drawing biological conclusions.

## Reproduce this summary

From the reading-group hub, point the [builder](../scripts/model_coverage.py)
at a full clone of [GRN_ODE](https://github.com/m9h/GRN_ODE).

```sh
python3 scripts/model_coverage.py ../GRN_ODE --check
```

The script uses Git and the Python standard library. It verifies the model
identities, recomputes retention labels from both engines' saved means and
reconciles the [original intervention inventory](https://github.com/m9h/GRN_ODE/blob/f45fed315f63c19f66690dffe676caf1681fe011/python/results/catalog-breaking-celliere29-20261116/coverage-index.json)
with the [Tyson](evidence/tyson-full-inventory-audit-20261126.json) and
[Ueda](evidence/ueda-complete-model-20261121.json) audits. The
[machine-readable table](evidence/model-coverage.json) includes source hashes.
The check uses archived results without repeating any integrations. For
simulation details, see the [protocol](https://github.com/m9h/GRN_ODE/blob/4e5ebcb2362f969f1006144e102adaee483a1f87/python/CATALOG_MEMORY.md)
and [current validation work](kinetics-validation.md).
