"""Check a retained Marhl audit and count shared histories only once globally."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

PLAN = "d5589646d0f6393eaf7a76635276e6ac585d949cc2718e52c1ccc7e3df83abb3"
# Branch reports use the canonical JSON fingerprint, the collection uses file bytes.
PLAN_FINGERPRINT = "4196b1bdd90d820033fd0dab3d90d357c8b5ce0368c777967e4f526c6f8eddc3"
INVENTORY = "a17f4c58c46e11aa890521874dd2dfb821f40dfacc3446bf0ba695e20afeaa42"
BASELINE = "b5f70bd5bd9a3c6273555ba22992a27965f0794869348491cd29cef30854934c"
CASE_MEMBERSHIP = "30dd4524cc21fc7460f69766eb5d2586b27a14e9c6818e085a3428788bbaef29"
LABELS = ("taylor128", "taylor192", "mpmath128", "mpmath192")
PAIRS = {f"{a}_vs_{b}" for a, b in combinations(LABELS, 2)}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(path, expected=None):
    raw = path.read_bytes()
    digest = sha256(raw).hexdigest()
    require(expected is None or digest == expected, f"Hash differs for {path.name}")
    return json.loads(raw), digest


def counts(rows):
    states = Counter(t["status"] for t in rows)
    require(not states.keys() - {"completed", "checkpointed", "pending", "preparation_failed"},
            "Unexpected task state")
    result = dict(required=len(rows), verified=states["completed"],
                  checkpointed=states["checkpointed"], pending=states["pending"])
    for task in rows:
        if task["status"] == "preparation_failed":
            require(task["complete_array_verified"] is False and task["checkpoint"] is None
                    and task["execution_status"] in {"restore_failed", "preparation_failed"}
                    and task["job_conclusion"] == "failure"
                    and set(task["extracted_file_sha256"]) == {"execution.json"},
                    "Inspect failed task before including it in the inventory")
            result["preparation_failed"] = states["preparation_failed"]
    return result


def by_case(cases, branches):
    uses = Counter()
    results = {}
    for name, case in cases.items():
        ids = case["required_potential_branches"]
        require(len(set(ids)) == len(ids) and set(ids) <= branches.keys(), "Duplicate or unknown history")
        uses.update(ids)
        rows = [task for bid in ids for task in branches[bid]]
        results[name] = counts(rows)
    require(uses.keys() == branches.keys(), "Omitted history")
    return results, dict(sorted(Counter(uses.values()).items()))


def check_complete(report, bid, rows):
    require(report["branch_id"] == bid and report["plan_sha256"] == PLAN_FINGERPRINT and
            report["inventory_sha256"] == INVENTORY and report["full_grid_compared"] and
            report["high_precision_agreement"] and report["status"] == "agreement" and
            report["acceptance"] == {"rtol": 2e-5, "atol": 1e-7} and
            report["comparisons"].keys() == PAIRS and report["samples"] > 0, "Unexpected audit")
    for label, task in zip(LABELS, rows, strict=True):
        item = report["reports"][label]
        require(item["report_sha256"] == task["report_sha256"] and
                item["trace"]["sha256"] == task["extracted_file_sha256"]["evidence/trajectory.npz"],
                "Comparison uses the wrong trajectory")
    for pair in report["comparisons"].values():
        errors = pair["per_observable_max_scaled_error"]
        require(pair["passed"] and pair["observables"] == len(errors) == 5 and
                pair["samples"] == report["samples"] and all(0 <= x <= 1 for x in errors.values()) and
                max(errors.values()) == pair["max_scaled_error"], "Invalid numerical comparison")


def verify_case(name, case, total):
    complete = total["required"] == total["verified"]
    require(case["baseline_passed"] and
            case["all_original_and_potential_controls_confirmed"] == complete,
            f"Case controls differ for {name}")
    passes = []
    paths = []
    for tag, engines in (("primary", LABELS[::2]), ("refined", LABELS[1::2])):
        search = case[tag + "_search"]
        require(tuple(search["engines"]) == engines and
                search["complete_conditional_search"] == (not search["unresolved_conditional_decisions"]),
                "Unexpected search settings or decisions")
        path = {}
        for key, trial in search["trials"].items():
            path[key] = {k: trial[k] for k in ("breakers", "responses")}
            require(set(trial["branches"].values()) <= set(case["required_potential_branches"]),
                    "Unexpected trial history")
            if complete:
                require(set(trial["scores"]) == set(LABELS) and not trial["missing_score_engines"]
                        and trial["passed"] == (not trial["controlled_classification_disagreements"]),
                        "Trial status differs from classifications")
        paths.append(path)
        ok = search["complete_conditional_search"] and all(t["passed"] for t in search["trials"].values())
        require(path and search["passed"] == ok and
                case[tag + "_matches_original_path"] == (path == case["original_path"]),
                "Search result differs")
        passes.append(ok)
    require(case["passed"] == (complete and all(passes)) and
            case["conditional_paths_agree"] == (paths[0] == paths[1]), "Case status differs")
    return case["passed"]


def summarize(folder):
    audit, audit_hash = load(folder / "audit.json")
    root = folder / "collection"
    data, digest = load(root / "collection.json", audit["collection_sha256"])
    require(data["plan_sha256"] == audit["plan_sha256"] == PLAN and
            data["inventory_sha256"] == audit["inventory_sha256"] == INVENTORY and
            data["selection_sha256"] == audit["selection_sha256"] and not data["verification_errors"],
            "Unexpected input plan or failed audit")
    require(len(data["tasks"]) == 1520 and len(data["branches"]) == 380 and
            len(audit["cases"]) == 12, "Incomplete scope")
    membership = {name: sorted(case["required_potential_branches"])
                  for name, case in audit["cases"].items()}
    encoded = json.dumps(membership, sort_keys=True, separators=(",", ":")).encode()
    require(sha256(encoded).hexdigest() == CASE_MEMBERSHIP, "Case membership changed")
    branches = {}
    agreed = 0
    for index, branch in enumerate(data["branches"]):
        bid = branch["branch_id"]
        require(bid not in branches and len(bid) == 64 and set(bid) <= set("0123456789abcdef"),
                "Invalid or repeated history")
        rows = data["tasks"][4*index:4*index+4]
        for i, task in enumerate(rows):
            require(task["index"] == 4*index+i and task["complete_array_verified"] ==
                    (task["status"] == "completed"), "Wrong task order or completion status")
            if task["complete_array_verified"]:
                require(task["branch_id"] == bid and task["request_label"] == LABELS[i],
                        "Wrong history or precision")
        branches[bid] = rows
        complete = counts(rows)["verified"]
        require(complete == branch["verified_arrays"], "Array count changed")
        if complete == 4:
            require(branch["status"] == "agreement" and branch["file"] == f"branches/{bid}.json",
                    "Inspect a new disagreement before publishing")
            report, _ = load(root / branch["file"], branch["sha256"])
            check_complete(report, bid, rows)
            agreed += 1
        else:
            require(branch["status"] == "incomplete", "Partial history counted as complete")
    baseline = counts(branches.pop(BASELINE))
    require(baseline["verified"] == 4 and audit["baseline_passed"], "Missing untreated control")
    cases, uses = by_case(audit["cases"], branches)
    passed = [name for name, case in audit["cases"].items() if verify_case(name, case, cases[name])]
    require(len(passed) == audit["selected_cases_passed"] and
            audit["historical_passing_cases_not_rerun"] == 26 and
            not audit["full_model_coverage_claimed"] and audit["numerical_integrations_performed"] == 0,
            "Unexpected case count or scope")
    details = {}
    for name in passed:
        case = audit["cases"][name]
        trials = case["primary_search"]["trials"]
        details[name] = dict(conditional_paths_agree=case["conditional_paths_agree"],
                             primary_matches_original=case["primary_matches_original_path"],
                             refined_matches_original=case["refined_matches_original_path"],
                             trial_path={k: t["breakers"] for k, t in trials.items()},
                             first_trial=trials["first"])
    totals = counts(data["tasks"])
    require(totals["verified"] == data["complete_arrays"] and agreed == data["complete_branches"],
            "Wrong totals")
    return dict(model_id=audit["model_id"], checked_at=data["checked_at"], audit_sha256=audit_hash,
                collection_sha256=digest, unique_tasks=totals, agreeing_histories=agreed,
                checked_comparisons=agreed*len(PAIRS), histories_by_number_of_cases=uses,
                untreated_control=baseline, cases=cases, selected_cases_passed=audit["selected_cases_passed"],
                passing_cases=sorted(passed), passing_details=details,
                historical_discrepancies=len(audit["historical_window_contradictions"]),
                raw_arrays_reintegrated=False, different_integrator_family_claimed=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Folder containing audit.json and collection/")
    args = parser.parse_args()
    print(json.dumps(summarize(args.folder), indent=2, sort_keys=True))
