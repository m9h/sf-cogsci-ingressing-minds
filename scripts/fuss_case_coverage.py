"""Rebuild the December 12 pre-submission coverage by case, including all possible trials."""
import argparse
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from check_fuss_log import ROOT, apply_additions, check, require
from inspect_fuss_pairs import REVISION


def evidence(name):
    return json.loads((ROOT / f"{name}-20261212.json").read_bytes())


def selection(c, ctx, proof):
    pilot = evidence("fuss-pilot-results")
    batch, = [v for v in evidence("three-batches") if v["model"] == "fuss"]
    mapping = {str(job["job_index"]): job["job_id"] for job in pilot["jobs"]}
    require(batch["source_revision"] == pilot["source_revision"] == REVISION and
            batch["attempt"] == 1 and set(map(int, mapping)) == set(ctx["plan"]["pilot_job_indices"]) and
            json.loads(batch["request"]["inputs"]["job_indices"]) == sorted(map(int, batch["jobs"])),
            "Unexpected source, attempt or selection")
    result = c.selection_header(REVISION)
    for item, ids in [(pilot, mapping), (batch, batch["jobs"])]:
        result["submissions"].append(dict(run_id=item["run_id"], run_attempt=1,
                                          job_indices=sorted(map(int, ids)), job_ids=ids))
    submitted = c.validate_selection(ctx, result, proof)
    require(len(submitted) == 96, "Unexpected number of earlier jobs")
    return result, submitted


def verified_log():
    def log(name):
        return gzip.decompress((ROOT / (name+"-20261212.jsonl.gz")).read_bytes())
    raw = log("fuss-pairs")
    for name in ("fuss-pairs-additions", "fuss-pairs-additions41"):
        raw = apply_additions(raw, log(name))
    summary = evidence("fuss-pairs-41")
    source = evidence("fuss-followup41")
    check(summary, raw)
    require(summary["collection_sha256"] == source["collection_sha256"] and
            summary["revision"] == source["source_revision"] == REVISION and
            summary["verified_arrays"] == source["combined_complete_arrays"] == 3130 and
            summary["binding_sha256"] == source["binding_sha256"], "Collection changed")
    return {row["branch_id"]: row for row in map(json.loads, raw.splitlines())}, source


def trial_groups(inventory):
    baseline = inventory["full_untreated_control"]
    cases = {}
    for name, case in inventory["cases"].items():
        trials = case["potential_trials"]
        require(len(trials) == 18 and all(len(t["branches"]) == 8 for t in trials.values()),
                "Unexpected trial count or control inventory")
        first = {baseline, *trials["first"]["branches"].values()}
        full = {baseline} | {b for t in trials.values() for b in t["branches"].values()}
        require(len(first) == 9 and len(full) == 85, "Case scope changed")
        cases[name] = (first, full)
    uses = Counter(b for _, full in cases.values() for b in full)
    require(len(cases) == 18 and uses.keys() == inventory["branches"].keys() and
            Counter(uses.values()) == {1: 1296, 18: 13}, "Unexpected shared controls")
    return cases, {b for b, count in uses.items() if count == len(cases)}


def rank(cases, shared, log, pending):
    def describe(ids):
        return dict(histories=len(ids), required=4*len(ids),
                    missing=sum(len(log[b]["missing"]) for b in ids),
                    unsubmitted=sorted(i for b in ids for i in pending.get(b, [])))
    coverage = {k: dict(first=describe(first), all_trials=describe(full))
                for k, (first, full) in cases.items()}
    # Prioritize a first trial with few missing outputs, including already queued work.
    closest = min(coverage, key=lambda k: (coverage[k]["first"]["missing"], k))
    priority = shared | cases[closest][0]
    targets = describe(priority)["unsubmitted"]
    require(len(targets) == len(set(targets)), "Overlapping jobs")
    return coverage, closest, priority, targets


def build(c, ctx):
    proof = c.worker.verify_source(ctx, REVISION)
    previous, submitted = selection(c, ctx, proof)
    log, source = verified_log()
    require(sha256((json.dumps(previous, indent=2)+"\n").encode()).hexdigest() ==
            source["selection_sha256"], "Selection bytes differ")
    plan = ctx["plan"]
    require(set(log) == set(ctx["inventory"]["branches"]) and
            source["binding_sha256"] == c.worker.BINDING_SHA, "History inventory differs")
    ids = {int(i): (s["run_id"], j) for s in previous["submissions"] for i, j in s["job_ids"].items()}
    completed = set()
    for row in source["verified_jobs"]:
        i = row["job_index"]
        require(i not in completed and ids[i] == (row["run_id"], row["job_id"]) and
                row["verified_complete_arrays"] == len(plan["jobs"][i]["tasks"]),
                "Duplicate, unbound or partial job")
        completed.add(i)
    verified = set()
    for task in plan["tasks"]:
        if task["state"] == "completed":
            require(log[task["branch_id"]]["traces"][task["label"]] == task["complete_array"]["sha256"],
                    "Changed original array")
            verified.add(task["index"])
    pending = defaultdict(list)
    for job in plan["jobs"]:
        if job["index"] in completed:
            verified.update(job["tasks"])
        if job["index"] not in submitted:
            task_id, = job["tasks"]
            task = plan["tasks"][task_id]
            require(job["kind"] == "scipy" and task["label"].startswith("scipy") and
                    task["label"] in log[task["branch_id"]]["missing"], "Invalid new request")
            pending[task["branch_id"]].append(job["index"])
    require(verified == {t["index"] for t in plan["tasks"] if
                         t["label"] in log[t["branch_id"]]["traces"]}, "Completed task set differs")
    cases, shared = trial_groups(ctx["inventory"])
    coverage, closest, priority, targets = rank(cases, shared, log, pending)
    require(c.worker.select_jobs(ctx, json.dumps(targets)) == targets and submitted.isdisjoint(targets),
            "Earlier job would be repeated")
    for b in priority:
        require(len(pending.get(b, [])) == len(log[b]["missing"]), "Previously submitted job outstanding")
        require(not log[b]["missing"] or log[b]["missing"] == ["scipy", "scipy_refined"],
                "Expected two verified COPASI results for each new pair")
    detail = {b: dict(shared=b in shared, verified=sorted(log[b]["traces"]),
                      job_indices=pending.get(b, [])) for b in sorted(priority)}
    return dict(revision=REVISION, selection_sha256=source["selection_sha256"],
                collection_sha256=source["collection_sha256"], scope=source["full_scope"],
                prior_runs=source["run_ids"], pre_submission_unassigned=sum(map(len, pending.values())),
                cases=coverage, shared_control_count=len(shared), first_trial=closest,
                target_histories=detail, job_indices=targets, completed_cases_claimed=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    args = parser.parse_args()
    repo = args.repo.resolve()
    require(subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip() == REVISION
            and not subprocess.check_output(["git", "-C", repo, "status", "--porcelain"]),
            "Use a clean checkout of the pinned scheduling revision")
    sys.path.insert(0, str(repo / "python"))
    from scripts import collect_fuss_requests as collector
    print(json.dumps(build(collector, collector.worker.context()), sort_keys=True, indent=2))
