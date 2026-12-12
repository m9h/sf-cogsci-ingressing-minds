"""Check Vilar label sensitivity from the archived window summaries and Taylor arrays."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

REVISION = "00f7a294c41cea036de3287a9214ea6b2035e194"
ENGINES = ("scipy_refined", "roadrunner_refined")
REPORT = Path(__file__).resolve().parents[1] / "docs/evidence/vilar-labels-20261212.json"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path, digest=None):
    data = path.read_bytes()
    if digest:
        require(hashlib.sha256(data).hexdigest() == digest, f"Digest mismatch in {path.name}")
    return json.loads(data)


def scaled(x, y):
    return abs(x-y) / (1e-7 + 2e-5 * np.maximum(abs(x), abs(y)))


def compare_arrays(root, evidence, row, cells, windows):
    index = row["index"]
    saved = read(evidence / row["expected_audit"], row["expected_audit_sha256"])
    summary, = saved["summaries"]
    require(summary["branch_id"] == cells["branch_id"] == row["selection"]["branch_id"],
            "Wrong Taylor branch")
    folder = root / f"partition-{index:02d}" / f"artifact-{row['artifact_id']}" / "payload"
    values = {}
    for label, digest in summary["trajectory_sha256"].items():
        key = f"evidence/{label}.npz"
        file = folder / key
        require(hashlib.sha256(file.read_bytes()).hexdigest() == digest ==
                row["public_evidence_sha256"][key], "Array changed")
        with np.load(file, allow_pickle=False) as archive:
            t, obs, v = (archive[k] for k in ("times", "observables", "values"))
        require(v.shape == (30001, 10) and np.isfinite(v).all() and len(set(obs)) == 10
                and np.all(np.diff(t) > 0) and t[0] == 0 and t[-1] == 300,
                "Invalid trace")
        if values:
            require(np.array_equal(t, times) and np.array_equal(obs, names), "Grid mismatch")
        times, names = t, obs
        values[label] = v
    for pair, expected in summary["comparisons"].items():
        left, right = pair.split("_vs_")
        passed = bool(np.all(scaled(values[left], values[right]) <= 1))
        require(passed == expected["passed"] == ("roadrunner" not in pair),
                "Unexpected precision comparison")
    # Inclusive endpoints and arithmetic means, as in catalog_repeated.summarize.
    means = np.array([values["taylor192"][(times >= start) & (times <= stop)].mean(axis=0)
                      for start, stop in windows.values()])
    counts = {}
    for engine in ENGINES:
        saved = cells["windows"][engine]
        refs = np.array([[saved[w][name]["mean"] for name in names] for w in windows])
        require(np.isfinite(refs).all() and means.shape == refs.shape == (6, 10),
                "Missing or nonfinite mean")
        counts[engine] = int(np.count_nonzero(scaled(means, refs) > 1))
    return counts


def analyze(repo, root):
    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args], text=True).strip()

    require(git("rev-parse", "HEAD") == REVISION and not git("status", "--porcelain"),
            "Use a clean checkout at the documented revision")
    src = repo / "python"
    sys.path.insert(0, str(src))
    from grn_memory.catalog_paired import WINDOWS
    from grn_memory.paired_scores import classification_key, response_score

    audit = read(src / "results/catalog-paired-scipy-vilar-cases/audit.json")
    evidence = src / "results/catalog-paired-vilar-retained-20261126"
    manifest = read(evidence / "manifest.json")
    require(audit["model_id"] == manifest["model_id"] == "BIOMD0000000035" and
            tuple(audit["recovery_engines"]) == ENGINES, "Unexpected audit")
    branches = {}
    for bid, entry in audit["branch_evidence"].items():
        record = read(src / entry["file"], entry["sha256"])
        require(record["branch_id"] == bid, "Branch mismatch")
        branches[bid] = record
    require(len(branches) == 58 and set(branches) == set(audit["required_branch_ids"]),
            "Missing branch evidence")
    selected = {r["selection"]["branch_id"]: r for r in manifest["selected"] if r["index"]}
    require(len(selected) == 16 and selected.keys() <= branches.keys(), "Unexpected selection")
    checks, open_cases, unfinished = {}, {}, {}
    ordered = sorted(audit["cases"].items(), key=lambda item: item[1]["status"] != "passed")
    for name, case in ordered:
        cells = {role: branches[bid] for role, bid in case["branches"].items()}
        require(len(cells) == 12, "Missing control")
        scores = {e: {r: response_score(cells, e, r) for r in case["responses"]} for e in ENGINES}
        if case["status"] == "passed":
            require(scores == case["scores"], "Published score did not reproduce")
            checks[name] = case["responses"]
            for arm, bid in case["branches"].items():
                if bid in selected and not selected[bid]["complete_arrays_audited"]:
                    unfinished[str(selected[bid]["index"])] = [name, arm]
            continue
        require(len(checks) == 3 and case["status"] == "failed", "Check reference cases first")
        mismatches = {k for k, b in cells.items() if b["status"] != "confirmed"}
        require(mismatches == set(case["unconfirmed_branches"]) ==
                {"paired_sham", "paired_normal", "paired_delayed"}, "Unexpected failed arms")
        arms = {}
        for arm in sorted(mismatches):
            row = selected[case["branches"][arm]]
            require(row["diagnostic_status"] == "precision_converged_native_mismatch",
                    "Unexpected diagnostic status")
            counts = compare_arrays(root, evidence, row, cells[arm], WINDOWS)
            arms[arm] = {"partition": row["index"], "window_means_outside_tolerance_of_192": counts}
        responses = {}
        for r in case["responses"]:
            left, right = [scores[e][r] for e in ENGINES]
            require(classification_key(left) == classification_key(right)
                    and left["paper_like"] == right["paper_like"], "Label disagreement")
            responses[r] = {"common_controlled_labels": classification_key(left),
                            "common_paper_like_labels": left["paper_like"],
                            "paired_cue_effects": {e: {t: scores[e][r][t]["cue_effects"]["paired"]["value"]
                                                       for t in ("normal", "delayed")} for e in ENGINES}}
        open_cases[name] = {"mismatches": arms, "responses": responses}
    require(sorted(map(int, unfinished)) == manifest["incomplete_selected_indices"]
            and len(open_cases) == 3 and sum(len(c["responses"]) for c in open_cases.values()) == 7
            and len({arm["partition"] for c in open_cases.values()
                     for arm in c["mismatches"].values()}) == 9, "Unexpected coverage")
    return {"revision": REVISION, "model": audit["model_id"], "reference_scores_reproduced": checks,
            "incomplete_precision_controls": unfinished, "diagnostic_only": open_cases,
            "case_recovery_claimed": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("reproduction", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    report = analyze(args.repo.resolve(), args.reproduction)
    if args.check:
        require(read(REPORT) == report, "Report changed")
        print("All published scores and diagnostic labels reproduced.")
    else:
        print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
