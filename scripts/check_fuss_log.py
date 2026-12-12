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
        require(bid not in replacement and set(row["traces"]) == {"copasi", "copasi_refined"},
                "Duplicate branch or unexpected new traces")
        replacement[bid] = line
    result = []
    for line in raw.splitlines(keepends=True):
        row = json.loads(line)
        bid = row["branch_id"]
        if bid in replacement:
            require(not row["traces"] and not row["comparisons"], "Would overwrite a prior result")
            line = replacement.pop(bid)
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
    updated = json.loads((ROOT / "fuss-pairs-current-20261212.json").read_bytes())
    followup = json.loads((ROOT / "fuss-followup39-20261212.json").read_bytes())
    additions = gzip.decompress((ROOT / "fuss-pairs-additions-20261212.jsonl.gz").read_bytes())
    require(updated["collection_sha256"] == followup["collection_sha256"] and
            updated["verified_arrays"] == followup["combined_complete_arrays"] and
            followup["prior_collection_sha256"] == report["collection_sha256"] and
            all(j in followup["verified_jobs"] for j in source["verified_jobs"]) and
            updated["carried_forward_pairs"] == total and
            updated["recomputed_pairs"] == updated["recomputed_histories"] == len(additions.splitlines()),
            "Invalid update provenance")
    n, current = check(updated, apply_additions(raw, additions))
    require(current == total + updated["recomputed_pairs"], "Wrong change in total")
    print(f"Checked {n} branch records and {current} saved comparisons.")
