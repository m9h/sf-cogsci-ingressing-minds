"""Reconcile audited continuation reports with the frozen 11,674-history index."""
import argparse
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parents[1] / "docs/evidence"
GROUPS = {362: "shared", 129: "terminal", 20: "remaining", 64: "remaining",
          271: "remaining", 359: "remaining"}
FINAL = {"confirmed", "mismatch", "incomplete"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as f:
        h = hashlib.sha256()
        for chunk in iter(lambda: f.read(1024*1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read(path, expected=None):
    require(expected is None or digest(path) == expected, f"Hash mismatch for {path.name}")
    return json.loads(path.read_bytes())


def reconcile(before, rows, expected):
    require(len(rows) == len(expected) and {r["record_id"] for r in rows} == expected,
            "Duplicate, missing or foreign history")
    after = {}
    for row in rows:
        bid = row["record_id"]
        old = before[bid]
        item = {k: row[k] for k in ("status", "complete_diagnostic", "verified_arrays")}
        status = item["status"]
        require(status in FINAL | {"interrupted", "not_started", "no_checkpoint"} and
                item["complete_diagnostic"] == (status in FINAL), "Invalid outcome")
        require(old["verified_arrays"] <= item["verified_arrays"] <= 4 and
                (status != "confirmed" or item["verified_arrays"] == 4),
                "Missing or excess trajectory")
        if old["complete_diagnostic"]:
            require(all(old[k] == v for k, v in item.items()), "Terminal outcome changed")
        after[bid] = item
    return after


def totals(data):
    return dict(histories=len(data), terminal=sum(r["complete_diagnostic"] for r in data.values()),
                arrays=sum(r["verified_arrays"] for r in data.values()),
                states=dict(Counter(r["status"] for r in data.values())))


def summarize(previous, folder, include_rest):
    old = read(EVIDENCE / "rohwer-combined-coverage-20261212.json")
    index = read(previous / "branch-index.json", old["summary"]["index_sha256"])
    scope = read(previous / "scope.json", old["scope_sha256"])
    require(index.keys() == scope["branches"].keys() and len(index) == 11674 and
            totals(index)["states"] == old["summary"]["states"], "Scope changed")
    common = {row["partition"]: bid for bid, row in old["common"].items()}
    require(set(common) == {129, 362}, "Unexpected common histories")
    changes = {}
    parts = {}
    for i, group in GROUPS.items():
        if group == "remaining" and not include_rest:
            continue
        metadata = folder / group
        run = read(metadata / "run.json")
        job, = [j for j in read(metadata / "jobs.json")["jobs"]
                if j["name"] == f"rohwer-later-continuation-{i}"]
        artifact, = [a for a in read(metadata / "artifacts.json")["artifacts"]
                     if a["name"].startswith(f"rohwer-controls-continuation-partition-{i}-")]
        archive = folder / "cache" / str(run["id"]) / "attempt-1" / f"artifact-{artifact['id']}"
        path = folder / f"audit-{i}.json"
        audited = read(path)
        job_data = read(archive / "evidence/execution.json", audited["execution_sha256"])
        require(job_data["run_id"] == str(job["run_id"]) == str(run["id"]) and
                job_data["run_attempt"] == "1" and job["run_attempt"] == run["run_attempt"] == 1 and
                job_data["source_revision"] == run["head_sha"] and
                job_data["partition_index"] == audited["index"] == i and
                job_data["plan_sha256"] == scope["control_plan_sha256"] and
                "sha256:" + digest(archive / "download.zip") == artifact["digest"] and
                audited["numerical_integrations_performed"] == 0 and
                not audited["case_recovery_claimed"], "Unexpected archive or execution")
        ids = {bid for bid, r in scope["branches"].items()
               if r["stage"] == "controls" and r["partition"] == i}
        prior = totals({bid: index[bid] for bid in ids})
        current = reconcile(index, audited["branches"], ids)
        require(not changes.keys() & ids and prior["arrays"] == audited["parent_arrays_preserved"]
                and totals(current)["arrays"] == audited["verified_arrays"], "Parent count mismatch")
        changes.update(current)
        part = dict(run_id=run["id"], job_id=job["id"], conclusion=job["conclusion"],
                    archive_sha256=artifact["digest"], artifact_id=artifact["id"],
                    parent_id=job_data["parent_artifact_id"], audit_sha256=digest(path),
                    prior=prior, current=totals(current))
        for row in audited["branches"]:
            bid = row["record_id"]
            if row["status"] == "mismatch" and not index[bid]["complete_diagnostic"]:
                proof = row["independent_audit"]
                require(proof["record_id"] == bid and proof["status"] == "mismatch" and
                        len(proof["comparisons"]) == 6 and all(
                            v["passed"] == (v["max_scaled_error"] <= 1)
                            for v in proof["comparisons"].values()) and any(
                            not v["passed"] for v in proof["comparisons"].values()),
                        "Invalid mismatch evidence")
                part.setdefault("new_mismatches", {})[bid] = proof["comparisons"]
        if i in common:
            bid = common[i]
            order = job_data["work_order"]
            attempted = job_data["attempted_now"]
            require(order[:len(attempted)] == attempted and order.count(bid) == 1 and
                    index[bid]["status"] == "not_started", "Unexpected scheduling order")
            part["control"] = dict(history=bid, position=order.index(bid)+1,
                                   attempted_histories=len(attempted), **current[bid])
            if current[bid]["status"] == "confirmed":
                branch, = [r for r in audited["branches"] if r["record_id"] == bid]
                proof = branch["independent_audit"]
                labels = ("roadrunner", "roadrunner_refined", "scipy", "scipy_refined")
                pairs = {f"{a}_vs_{b}" for a, b in combinations(labels, 2)}
                errors = proof["comparisons"]
                require(proof["record_id"] == bid and proof["status"] == "confirmed" and
                        proof["samples"] == branch["sample_count"] and
                        set(proof["traces"]) == set(labels) and errors.keys() == pairs,
                        "Incomplete shared control")
                for result in errors.values():
                    values = result["per_observable_max_scaled_error"]
                    require(result["passed"] and result["samples"] == proof["samples"] and
                            result["observables"] == len(values) and min(values.values()) >= 0 and
                            max(values.values()) == result["max_scaled_error"] <= 1,
                            "Failed shared control comparison")
                part["control"].update(samples=proof["samples"], traces=proof["traces"],
                                       comparisons=errors)
        parts[i] = part
    combined = index | changes
    if include_rest:
        reference = read(folder / "summary.json")
        coverage = read(folder / "updated-coverage.json", reference["coverage_sha256"])
        require(coverage.keys() == combined.keys() and all(
            {k: row[k] for k in ("verified_arrays", "complete_diagnostic", "status")} == coverage[bid]
            for bid, row in combined.items()), "Combined coverage changed")
    return dict(prior_index_sha256=old["summary"]["index_sha256"], before=totals(index),
                after=totals(combined), partitions=parts, common_to_cases=123,
                case_replay_performed=False, whole_model_pass_claimed=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--include-rest", action="store_true")
    args = parser.parse_args()
    print(json.dumps(summarize(args.previous, args.folder, args.include_rest), indent=2, sort_keys=True))
