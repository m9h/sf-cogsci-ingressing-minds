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
    require(report["branch_status"] == dict(full_agreement=counts["4"], no_pair=counts["0"]+counts["1"],
            partial_agreement=counts["2"]+counts["3"]), "Wrong coverage by branch")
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
    for jobs, name, delta in [(39, "current", "additions"), (41, "41", "additions41")]:
        updated = json.loads((ROOT / f"fuss-pairs-{name}-20261212.json").read_bytes())
        followup = json.loads((ROOT / f"fuss-followup{jobs}-20261212.json").read_bytes())
        additions = gzip.decompress((ROOT / f"fuss-pairs-{delta}-20261212.jsonl.gz").read_bytes())
        require(updated["collection_sha256"] == followup["collection_sha256"] and
                updated["verified_arrays"] == followup["combined_complete_arrays"] and
                followup["prior_collection_sha256"] == source["collection_sha256"] and
                followup["verified_reused_payloads"] == len(source["verified_jobs"]) and
                len(followup["verified_jobs"]) == jobs + 2 and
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
        source = followup
    print(f"Checked {n} branch records and {total} saved comparisons.")
