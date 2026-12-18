"""Reconcile two Marhl audits and check every resumed observation against its original bytes."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

import numpy as np

from marhl_coverage import load, require, summarize


def verify_prefix(prefix, values):
    require(prefix.ndim == values.ndim == 2 and prefix.shape[1] == values.shape[1] == 5 and
            prefix.dtype == values.dtype == np.float64 and 0 < len(prefix) <= len(values) and
            prefix.tobytes() == values[:len(prefix)].tobytes(), "Restored prefix changed")
    return len(prefix)


def samples(root, row, filename):
    path = root / "collection/artifacts" / str(row["artifact_id"]) / "payload/evidence" / filename
    require(sha256(path.read_bytes()).hexdigest() == row["extracted_file_sha256"]["evidence/"+filename],
            "Stored array digest changed")
    with np.load(path, allow_pickle=False) as archive:
        return archive["values" if filename == "trajectory.npz" else "observations"]


def reconcile(previous, current, expected_hash):
    old, _ = load(previous / "collection/collection.json", expected_hash)
    report = summarize(current)
    new, _ = load(current / "collection/collection.json", report["collection_sha256"])
    require(len(old["tasks"]) == len(new["tasks"]) == 1520 and
            old["plan_sha256"] == new["plan_sha256"] and old["inventory_sha256"] == new["inventory_sha256"]
            and not old["verification_errors"], "Changed protocol or invalid previous audit")
    changes = {}
    unchanged = 0
    for i, (a, b) in enumerate(zip(old["tasks"], new["tasks"], strict=True)):
        require(i == a["index"] == b["index"], "Task order changed")
        if a["job_id"] == b["job_id"]:
            for key in ("run_id", "status", "archive_sha256", "extracted_file_sha256", "complete_array_verified"):
                require(a.get(key) == b.get(key), f"Changed evidence for unchanged job {i}")
            unchanged += int(b["complete_array_verified"])
            continue
        require(not a["complete_array_verified"] and b["job_status"] == "completed" and
                b["status"] in ("checkpointed", "completed"), "Unexpected reassignment or failure")
        row = dict(previous_job=a["job_id"], job=b["job_id"], run=b["run_id"],
                   archive=b["artifact_id"], archive_sha256=b["archive_sha256"],
                   status=b["status"], label=b["request_label"], branch=b["branch_id"],
                   checkpoint_sha256=b["checkpoint"]["sha256"])
        checkpoint = samples(current, b, "checkpoint.npz")
        require(len(checkpoint) == b["checkpoint"]["saved_samples"], "Wrong sample count")
        if b["complete_array_verified"]:
            trace = samples(current, b, "trajectory.npz")
            require(trace.shape == checkpoint.shape, "Incomplete final checkpoint")
            verify_prefix(checkpoint, trace)
        if a["status"] == "checkpointed":
            require(a["archive_sha256"] == b["parent_archive_verified"] and
                    a["branch_id"] == b["branch_id"] and a["request_label"] == b["request_label"],
                    "Wrong archived parent or numerical settings")
            row["prefix"] = verify_prefix(samples(previous, a, "checkpoint.npz"), checkpoint)
        else:
            require(a.get("pending_reason") == "missing_artifact" and
                    b["missing_output_parent"]["job_id"] == a["job_id"], "Missing-output job differs")
        row["samples"] = len(checkpoint)
        changes[str(i)] = row
    counts = Counter(x["status"] for x in changes.values())
    require(unchanged == old["complete_arrays"] and
            new["complete_arrays"] == unchanged + counts["completed"], "Total differs")
    report["update"] = dict(previous_collection=expected_hash, preserved_arrays=unchanged,
                            new_outputs=changes, outcomes=dict(counts),
                            preserved_samples=sum(x.get("prefix", 0) for x in changes.values()))
    return report


def trial_context(current, inventory_path, report):
    audit, _ = load(current / "audit.json", report["audit_sha256"])
    inventory, _ = load(inventory_path, audit["inventory_sha256"])
    pending = {index: row["branch"] for index, row in report["update"]["new_outputs"].items()
               if row["status"] == "checkpointed"}
    result = {}
    for key, case in audit["cases"].items():
        controls = []
        for name, trial in inventory["cases"][key]["potential_trials"].items():
            for role, bid in trial["branches"].items():
                for index, branch in pending.items():
                    if branch == bid:
                        controls.append(dict(task=int(index), trial=name, role=role))
        if not controls:
            continue
        searches = {}
        for tag in ("primary_search", "refined_search"):
            search = case[tag]
            searches[tag] = dict(trials=list(search["trials"]),
                                 unresolved=search["unresolved_conditional_decisions"],
                                 complete=search["complete_conditional_search"],
                                 passed=search["passed"])
        result[key] = dict(controls=controls, searches=searches, passed=case["passed"])
    require({str(c["task"]) for r in result.values() for c in r["controls"]} == set(pending),
            "Unmapped checkpoint")
    return dict(inventory_sha256=audit["inventory_sha256"], cases=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path)
    parser.add_argument("current", type=Path)
    parser.add_argument("previous_report", type=Path)
    parser.add_argument("inventory", type=Path)
    args = parser.parse_args()
    old_report, _ = load(args.previous_report)
    report = reconcile(args.previous, args.current, old_report["collection_sha256"])
    report["trial_context"] = trial_context(args.current, args.inventory, report)
    print(json.dumps(report, sort_keys=True, indent=2))
