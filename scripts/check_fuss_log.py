"""Check the retained Fuss log against the summary using only the standard library."""
from collections import Counter
import gzip
import hashlib
from itertools import combinations
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / "docs/evidence"
LABELS = ("copasi", "copasi_refined", "scipy", "scipy_refined")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check(report, raw):
    require(hashlib.sha256(raw).hexdigest() == report["comparison_log_sha256"], "Changed log")
    counts, pairs, worst, seen = Counter(), Counter(), {}, set()
    for line in raw.splitlines():
        row = json.loads(line)
        bid, traces = row["branch_id"], row["traces"]
        require(bid not in seen and re.fullmatch("[a-f0-9]{64}", bid), "Invalid or repeated branch")
        seen.add(bid)
        require(set(traces) <= set(LABELS) and all(re.fullmatch("[a-f0-9]{64}", h)
                for h in traces.values()), "Invalid trace identity")
        require(row["missing"] == [k for k in LABELS if k not in traces], "Wrong missing labels")
        counts[str(len(traces))] += 1
        expected = {a+"_vs_"+b for a, b in combinations(LABELS, 2) if a in traces and b in traces}
        require(expected == row["comparisons"].keys(), "Wrong comparison inventory")
        samples = set()
        for key, comparison in row["comparisons"].items():
            samples.add(comparison["samples"])
            per_variable = comparison["per_observable_max_scaled_error"]
            maximum = comparison["max_scaled_error"]
            require(comparison["observables"] == len(per_variable) == 12 and
                    all(math.isfinite(v) and v >= 0 for v in per_variable.values()) and
                    maximum == max(per_variable.values()) == per_variable[comparison["worst_observable"]],
                    "Inconsistent maximum")
            require(comparison["passed"] is True and maximum <= 1, "Unexpected failed comparison")
            if key not in worst or maximum > worst[key]["max_scaled_error"]:
                worst[key] = dict(branch_id=bid, **{k: comparison[k] for k in
                                   ("max_scaled_error", "worst_observable", "worst_time")})
            pairs[key] += 1
        require(not expected or len(samples) == 1 and min(samples) > 0, "Inconsistent sample count")
    require(len(seen) == report["required_branches"] == 1309 and
            counts == report["available_arrays_per_branch"], "Wrong branch counts")
    require(sum(int(k)*v for k, v in counts.items()) == report["verified_arrays"] and
            report["verified_arrays"] + report["unavailable_arrays"] == 5236, "Wrong trace counts")
    require(worst == report["worst_scaled_error_by_pair"] and not report["disagreements"] and
            {k: {"pass": v} for k, v in pairs.items()} == report["comparisons"] and
            sum(pairs.values()) == report["total_pairs"], "Wrong pair totals or maxima")
    statuses = dict(full_agreement=counts["4"], no_pair=counts["0"]+counts["1"],
                    partial_agreement=counts["2"]+counts["3"])
    require(report["branch_status"] == {k: v for k, v in statuses.items() if v},
            "Wrong coverage by branch")
    return len(seen), sum(pairs.values())


def apply_additions(raw, additions):
    replacement = {}
    for line in additions.splitlines(keepends=True):
        row = json.loads(line)
        bid = row["branch_id"]
        require(bid not in replacement and set(row["traces"]) <= set(LABELS),
                "Duplicate branch or unexpected new traces")
        replacement[bid] = line
    result = []
    for line in raw.splitlines(keepends=True):
        row = json.loads(line)
        bid = row["branch_id"]
        if bid in replacement:
            line = replacement.pop(bid)
            new = json.loads(line)
            require(row["traces"].items() < new["traces"].items(),
                    "Update must add a trace and preserve every prior hash")
            require(all(new["comparisons"].get(key) == value
                        for key, value in row["comparisons"].items()),
                    "Would overwrite a prior comparison")
        result.append(line)
    require(not replacement, "Unknown branch in update")
    return b"".join(result)


def check_trial(trial, report, raw):
    """Match the nine histories and all 54 comparisons to the saved numerical replay."""
    rows = {r["branch_id"]: r for r in map(json.loads, raw.splitlines())}
    histories = trial["baseline_and_controls"]
    roles = {"baseline"} | {h+"_"+cue for h in ("none", "history", "breaker", "history_breaker")
                            for cue in ("cue", "sham")}
    require(set(histories) == roles and len({h["branch_id"] for h in histories.values()}) == 9,
            "Incomplete trial history inventory")
    require(trial["collection_sha256"] == report["collection_sha256"] and
            trial["revision"] == report["revision"] and trial["acceptance"] == report["acceptance"]
            and trial["trial"] == "first" and trial["case"] == "srco__up--srci__up"
            and not trial["whole_case_pass_claimed"] and not trial["whole_model_pass_claimed"],
            "Wrong trial or claim")
    for history in histories.values():
        row = rows[history["branch_id"]]
        require(not row["missing"] and row["traces"] == history["traces"]
                and len(row["comparisons"]) == 6 and all(c["passed"] for c in row["comparisons"].values())
                and {k: v["max_scaled_error"] for k, v in row["comparisons"].items()}
                == history["max_scaled_error"], "Unverified trial trace or comparison")


if __name__ == "__main__":
    report = json.loads((ROOT / "fuss-pairs-20261212.json").read_bytes())
    source = json.loads((ROOT / "fuss-followup34-20261212.json").read_bytes())
    require(report["collection_sha256"] == source["collection_sha256"] and
            report["verified_arrays"] == source["combined_complete_arrays"], "Wrong collection")
    raw = gzip.decompress((ROOT / "fuss-pairs-20261212.jsonl.gz").read_bytes())
    n, total = check(report, raw)
    # The numerical replay always compares against the first retained log.
    # Archive checks and compact changes to the log use the immediate parent.
    base = {r["branch_id"]: r for r in map(json.loads, raw.splitlines())}
    updates = [
        (41, "current", "followup39", "additions", "20261212"),
        (43, "41", "followup41", "additions41", "20261212"),
        (63, "shared", "shared", "shared", "20261215"),
        (116, "full", "full", "full", "20261216"),
    ]
    for jobs, name, batch, delta, date in updates:
        updated = json.loads((ROOT / f"fuss-pairs-{name}-{date}.json").read_bytes())
        followup = json.loads((ROOT / f"fuss-{batch}-{date}.json").read_bytes())
        additions = gzip.decompress((ROOT / f"fuss-pairs-{delta}-{date}.jsonl.gz").read_bytes())
        require(updated["collection_sha256"] == followup["collection_sha256"] and
                updated["verified_arrays"] == followup["combined_complete_arrays"] and
                followup["prior_collection_sha256"] == source["collection_sha256"] and
                followup["verified_reused_payloads"] == len(source["verified_jobs"]) and
                len(followup["verified_jobs"]) == jobs and
                all(j in followup["verified_jobs"] for j in source["verified_jobs"]) and
                all(updated[k] == report[k] for k in ("acceptance", "revision", "binding_sha256", "requests")),
                "Invalid update provenance")
        raw = apply_additions(raw, additions)
        n, total = check(updated, raw)
        changed = [row for row in map(json.loads, raw.splitlines())
                   if row["traces"] != base[row["branch_id"]]["traces"]]
        replayed = sum(len(row["comparisons"]) for row in changed)
        require(len(changed) == updated["recomputed_histories"] and
                replayed == updated["recomputed_pairs"] and
                total - replayed == updated["carried_forward_pairs"], "Wrong replay counts")
        if name == "shared":
            trial = json.loads((ROOT / "fuss-first-trial-20261215.json").read_bytes())
            check_trial(trial, updated, raw)
        source = followup
    print(f"Checked {n} branch records and {total} saved comparisons.")
