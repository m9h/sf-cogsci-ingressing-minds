"""Check the exact prefix and all six raw comparisons for Marhl task 1379."""
import argparse
from itertools import combinations
import json
from pathlib import Path

import numpy as np

from marhl_coverage import LABELS, PAIRS, load, require
from hashlib import sha256


def check_values(prefix, checkpoint, traces, times, names):
    require(set(traces) == set(LABELS) and len(names) == len(set(names)) == 5
            and np.isfinite(times).all() and (np.diff(times) > 0).all(), "Invalid grid")
    require(all(x.shape == (len(times), len(names)) and x.dtype == np.float64
                for x in [checkpoint, *traces.values()]), "Invalid trace")
    require(prefix.shape == (len(prefix), len(names)) and 0 < len(prefix) < len(times) and
            prefix.dtype == checkpoint.dtype and prefix.tobytes() == checkpoint[:len(prefix)].tobytes()
            and checkpoint.tobytes() == traces["mpmath192"].tobytes(), "Saved sample changed")
    errors = {}
    for a, b in combinations(LABELS, 2):
        left, right = traces[a], traces[b]
        scaled = np.abs(left-right) / (1e-7 + 2e-5*np.maximum(np.abs(left), np.abs(right)))
        require(np.isfinite(scaled).all() and np.max(scaled) <= 1, "Pointwise disagreement")
        errors[f"{a}_vs_{b}"] = dict(zip(names, scaled.max(axis=0).tolist(), strict=True))
    require(errors.keys() == PAIRS, "Incomplete comparisons")
    return dict(samples=len(times), prefix_samples=len(prefix), identical_prefix_bytes=prefix.nbytes,
                added_samples=len(times)-len(prefix), checked_values=len(errors)*len(names)*len(times),
                atol=1e-7, rtol=2e-5, per_observable_max_scaled_errors=errors,
                max_scaled_error=max(max(v.values()) for v in errors.values()), raw_integrations=0)


def inspect(folder, collection_hash):
    data, _ = load(folder / "collection.json", collection_hash)
    tasks = data["tasks"][1376:1380]
    bid = data["branches"][1379//4]["branch_id"]
    traces, hashes = {}, {}
    for i, (task, label) in enumerate(zip(tasks, LABELS, strict=True), start=1376):
        require(task["index"] == i and task["branch_id"] == bid and task["request_label"] == label
                and task["complete_array_verified"], "Unexpected task or precision")
        root = folder / "artifacts" / str(task["artifact_id"]) / "payload/evidence"
        path = root / "trajectory.npz"
        hashes[label] = sha256(path.read_bytes()).hexdigest()
        require(hashes[label] == task["extracted_file_sha256"]["evidence/trajectory.npz"], "Wrong trace")
        with np.load(path, allow_pickle=False) as trace:
            if i == 1376:
                times, names = trace["times"], trace["observables"]
            require(np.array_equal(times, trace["times"]) and np.array_equal(names, trace["observables"]),
                    "Grid or observable order changed")
            traces[label] = trace["values"]
    meta = json.loads((root / "restore-provenance.json").read_bytes())["history"][-1]
    require(meta["parent_job_id"] == 136398542702 and meta["artifact_id"] == 15391410384
            and meta["archive_sha256"] == tasks[-1]["parent_archive_verified"]
            and meta["validation"]["checkpoint"]["state_validated_in_matching_runtime"],
            "Unverified parent")
    path = folder / "artifacts/15391410384/payload/evidence/checkpoint.npz"
    parent_hash = sha256(path.read_bytes()).hexdigest()
    require(parent_hash == meta["validation"]["checkpoint"]["sha256"], "Wrong parent checkpoint")
    with np.load(path, allow_pickle=False) as old, np.load(root / "checkpoint.npz", allow_pickle=False) as new:
        result = check_values(old["observations"], new["observations"], traces, times, names)
    return dict(result, trajectory_hashes=hashes, branch_id=bid, parent_checkpoint=parent_hash)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("collection", type=Path)
    p.add_argument("collection_sha256")
    args = p.parse_args()
    print(json.dumps(inspect(args.collection, args.collection_sha256), indent=2, sort_keys=True))
