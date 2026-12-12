"""Map every conditional Ciliberto control and replay the three disputed diagnostics."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile

import numpy as np

REVISION = "4e5ebcb2362f969f1006144e102adaee483a1f87"
EVIDENCE = Path(__file__).resolve().parents[1] / "docs/evidence"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def difference(x, y, times, settings):
    """Count distinct failing time points separately from variable-time observations."""
    errors = np.abs(x-y) / (settings["atol"] + settings["rtol"] * np.maximum(abs(x), abs(y)))
    require(np.isfinite(errors).all(), "Nonfinite comparison")
    failed = errors > 1
    points = np.flatnonzero(failed.any(axis=1))
    return dict(failing_observations=int(failed.sum()), failing_samples=len(points),
                first_failure=float(times[points[0]]) if len(points) else None,
                last_failure=float(times[points[-1]]) if len(points) else None,
                disjoint_runs=int(bool(len(points))) + int(np.count_nonzero(np.diff(points) > 1)))


def compare_means(left, right, settings):
    require(left.keys() == right.keys() and len(left) == 13, "Missing trial window")
    values = []
    for window, data in left.items():
        require(data.keys() == right[window].keys() and len(data) == 20, "Missing observable")
        for signal, stats in data.items():
            a, b = stats["mean"], right[window][signal]["mean"]
            error = abs(a-b)/(settings["atol"] + settings["rtol"]*max(abs(a), abs(b)))
            require(np.isfinite(error), "Invalid mean")
            values.append((error, window, signal))
    error, window, signal = max(values)
    return dict(checked=len(values), failed=sum(e > 1 for e, _, _ in values),
                max_scaled_error=error, window=window, observable=signal)


def inspect(full, context, archive, artifact, row):
    plan, inv, _, info, grid = context
    bid = row["record_id"]
    require(archive.is_file() and not archive.is_symlink() and
            archive.stat().st_size == artifact["size_in_bytes"] and
            "sha256:" + full.digest(archive) == artifact["digest"], "Unverified original ZIP")
    spec = inv["branches"][bid]
    times = grid[grid <= spec["stop"]]
    trains = [full.ResetTrain(**t) for t in spec["reset_trains"]]
    traces = {}
    with zipfile.ZipFile(archive) as z, TemporaryDirectory() as tmp:
        names = z.namelist()
        for name in ("report.json", bid+".json", *(bid+"-"+s+".npz" for s in full.LABELS)):
            key = bid+"/"+name
            require(names.count(key) == 1, "Expected exactly one copy of each input")
            with z.open(key) as source, (Path(tmp)/name).open("xb") as target:
                shutil.copyfileobj(source, target)
        report_path = Path(tmp)/"report.json"
        require(full.digest(report_path) == row["report_sha256"], "Wrong task report")
        report = full.read(report_path)
        record = full.read(Path(tmp)/(bid+".json"))
        require(record["record_id"] == bid and record["specification"] == spec and
                record["fingerprint"] == report["fingerprint"] and
                report["requests"] == plan["requests"] and report["acceptance"] == plan["acceptance"]
                and report["model_sha256"] == info["sha256"], "Unexpected numerical inputs")
        for label in full.LABELS:
            saved = record["traces"][label]
            traces[label] = full.first.load_saved(
                Path(tmp)/(bid+"-"+label+".npz"), saved, times, info["observables"],
                record["integrations"][label], label, plan["requests"][label], trains, info["sha256"])
    require(spec["stop"] == 2210., "Expected third-trial diagnostic")
    windows = {k: full.summarize(v, full.trial_windows(3)) for k, v in traces.items()}
    checks, failures, means = {}, {}, {}
    for a, b in combinations(full.LABELS, 2):
        key = a+"_vs_"+b
        comparison = full.comparison(traces[a], traces[b], **plan["acceptance"])
        checks[key] = comparison
        means[key] = compare_means(windows[a], windows[b], plan["acceptance"])
        if not comparison["passed"]:
            stats = difference(traces[a].iloc[:, 1:].to_numpy(), traces[b].iloc[:, 1:].to_numpy(),
                               times, plan["acceptance"])
            failures[key] = dict(stats, **{k: comparison[k] for k in
                                 ("max_scaled_error", "worst_time", "worst_observable")})
    require(checks == record["comparisons"] and len(checks) == 6 and
            set(failures) == set(row["failed_comparisons"]) and
            max(v["max_scaled_error"] for v in checks.values()) == row["max_scaled_error"],
            "Original comparisons did not reproduce")
    return dict(artifact_id=artifact["id"], archive_sha256=artifact["digest"],
                samples=len(times), observables=len(info["observables"]),
                traces=record["traces"], checked_pairs=len(checks), failures=failures,
                window_mean_comparisons=means)


def coverage(cases, baseline, statuses):
    seen, result, affected = set(), {}, {}
    for name, case in cases.items():
        histories = {baseline}
        for trial, detail in case["potential_trials"].items():
            for role, bid in detail["branches"].items():
                histories.add(bid)
                if statuses[bid] == "mismatch":
                    affected.setdefault(bid, []).append(dict(case=name, trial=trial, role=role))
        seen.update(histories)
        result[name] = dict(required=len(histories),
                            counts=dict(Counter(statuses[b] for b in histories)))
    require(seen == statuses.keys(), "Case union incomplete")
    return result, affected


def main(repo, archives):
    require(subprocess.check_output(["git", "-C", repo, "rev-parse", "HEAD"], text=True).strip() == REVISION
            and not subprocess.check_output(["git", "-C", repo, "status", "--porcelain"]),
            "Use a clean pinned GRN_ODE checkout")
    sys.path.insert(0, str(repo / "python"))
    from scripts import audit_ciliberto_full_cases as full
    context, first = full.load_context()
    scope = full.scope(context, first)
    inv = context[1]
    early = full.read(EVIDENCE/"ciliberto-first-complete-20261121.json")
    later = full.read(EVIDENCE/"ciliberto-112-union-20261212.json")
    folder = repo/"python/results/catalog-breaking-ciliberto-full-inventory-20261118"
    reused = folder/"reused-recovery-audit.json"
    require(full.digest(reused) == full.read(folder/"inventory.json")["reused_audit_sha256"],
            "Published report changed")
    entries = {}
    for stage, rows in [("published", full.read(reused)["branches"]), ("diagnostics", early["branches"])]:
        for row in rows:
            bid = row["record_id"]
            spec = scope["branches"][bid]
            require(spec["stage"] == stage and bid not in entries and row["status"] in ("confirmed", "mismatch")
                    and spec["partition"] == row.get("partition"), "Wrong early record")
            entries[bid] = row["status"]
    require(len(entries) == 475 and later["source"] == REVISION and
            later["model_id"] == inv["model_id"] == scope["model_id"], "Wrong scope")
    selection = repo/"python/results/catalog-breaking-ciliberto-archive-preservation-20261126/selection.json"
    require(full.digest(selection) == later["selection_sha256"], "Selection changed")
    partitions = full.read(selection)["selected"]
    ready = {t["index"]: t for t in later["partitions"]}
    require(len(ready) == len(later["partitions"]) == later["verified_partitions"], "Repeated partition")
    for i, part in enumerate(partitions):
        require(part["index"] == i and (i not in ready or ready[i]["confirmed"] == len(part["branches"])),
                "Incorrect report size")
        for row in part["branches"]:
            bid = row["record_id"]
            source = scope["branches"][bid]
            require(source["stage"] == "controls" and source["partition"] == i and bid not in entries,
                    "Wrong control partition")
            entries[bid] = "confirmed" if i in ready else "awaiting_audit"
    require(len(entries) == 7334 and len(entries)-list(entries.values()).count("awaiting_audit")
            == 475+later["confirmed_later_branches"], "Incomplete combined assignment")
    cases, affected = coverage(inv["cases"], inv["full_untreated_control"], entries)
    disagreements = {}
    for row in early["branches"]:
        if row["status"] == "mismatch":
            artifact, = [a for a in early["original_artifacts"] if a["name"] ==
                         f"ciliberto-breaking-{inv['model_id']}-partition-{row['partition']}-attempt-1"]
            path = archives/f"artifact-{artifact['id']}.zip"
            disagreements[row["record_id"]] = inspect(full, context, path, artifact, row)
    require(disagreements.keys() == affected.keys() and len(disagreements) == 3, "Missing dispute")
    return dict(revision=REVISION, model_id=inv["model_id"], acceptance=context[0]["acceptance"],
                summary=dict(Counter(entries.values())), cases=cases, affected=affected,
                disputes=disagreements, new_integrations=0, case_scores_recomputed=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("archives", type=Path)
    args = parser.parse_args()
    print(json.dumps(main(args.repo.resolve(), args.archives), indent=2, sort_keys=True, allow_nan=False))
