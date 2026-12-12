# When two simulations give the same answer to a narrower question

For the three open paired-stimulation cases in the Vilar oscillator, the
choice of solver changes the predicted size of a response. **It leaves the
labels unchanged for all seven measured responses.** The catalog still
reports 4,205 of 4,208 cases passing. Its numerical test requires agreement
over the entire trajectory.

## A question for Tuesday

After raising DAp and DR together, how much does a delayed cue change DA?
Subtract the mean with a sham from the mean with the cue over the same
50 time units. Refined SciPy gives **732.66** and refined RoadRunner gives
**812.94** in the model's units. Both classify the response as a candidate
for a joint exposure effect. Would you trust these calculations equally to
predict the direction of a change and to choose its magnitude?

A joint exposure candidate has a resolved cue effect that exceeds the
simpler histories in the same direction and a nonadditive interaction in
that direction. An unpaired training control would still be needed to test
whether simultaneous pairing matters. The study-style association flag
was false for all seven responses under both solvers. That flag uses
different preconditions and thresholds from the controlled comparison.

| Inputs raised together | Responses | Controlled cue classification at both probe times | Retention after removing the cue |
|---|---|---|---|
| DAp and DR | DA, DRp, MR, R | Joint exposure candidate | Below half for the usual probe, at least half for the delayed probe |
| DAp and DRp | DA | Joint exposure candidate | At least half for both |
| DAp and MR | DA, DR | Cue response also compatible with simpler histories | At least half for both |

## What was checked

The [replay script](../scripts/vilar_labels.py) checks the hashes of the
58 branch reports in the [six-case audit](https://github.com/m9h/GRN_ODE/tree/00f7a294c41cea036de3287a9214ea6b2035e194/python/results/catalog-paired-scipy-vilar-cases).
It reproduces all saved scores in the three passing cases first. For each open
case it then scores the 12 histories separately for each solver, using the
same [scoring functions](https://github.com/m9h/GRN_ODE/blob/00f7a294c41cea036de3287a9214ea6b2035e194/python/grn_memory/paired_scores.py).
All controlled classifications, directions and study-style labels match.
The [results](evidence/vilar-labels-20261212.json) retain both sets of cue
effects. These are diagnostic scores from saved summaries. They leave the
published pass criteria and case decisions intact.

Each open case has three disputed histories after joint training, one
with a sham, one with the usual cue and one with a delayed cue. We checked
all 27 saved arrays for these nine histories. At 30,001 time points per
history, the two Taylor integrations at 128 and 192 bits agree within
tolerance. Each disagrees with the archived RoadRunner trajectory somewhere
on its grid. The comparison allows an absolute difference of
`1e-7 + 2e-5 × max(|a|, |b|)` per observation.

Averaging can hide these differences. For DAp and MR, all 180 window means
(three histories × six intervals × ten variables) from **each** refined
solver agree with 192-bit Taylor under the same tolerance. For DAp and DR,
at least one mean differs in each history for both solvers. This comparison
of means is separate from the full trajectory check. No Taylor values were
substituted into the scores.

The four unfinished Taylor runs (8, 9, 11, 16) are extra controls for **two
already passing cases**. Finishing those runs alone cannot resolve these
three discrepancies. This diagnostic concerns paired stimulation only.
The separate intervention audit for Vilar remains open.

## Offline replay

Follow the [retained release instructions](https://github.com/m9h/GRN_ODE/tree/00f7a294c41cea036de3287a9214ea6b2035e194/python/results/catalog-paired-vilar-retained-20261126#reproduce)
to create the extracted audit directory. Use a clean GRN_ODE checkout at
`00f7a294c41cea036de3287a9214ea6b2035e194` with its Python dependencies installed.
From this hub, with that checkout alongside it, run

```sh
../GRN_ODE/python/.venv/bin/python -B scripts/vilar_labels.py ../GRN_ODE /tmp/vilar-fresh-audit --check
```

Omit `--check` to print the JSON. The replay performs no new integrations.
