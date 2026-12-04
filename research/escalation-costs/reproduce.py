#!/usr/bin/env python3
"""Reproduce exhibits from sanitized numerical observations, offline."""
import argparse
import hashlib
import json
from pathlib import Path

from metrics import POLICIES, ROUTES, matched_random, summarize, validate

HERE = Path(__file__).resolve().parent


def load_data(path):
    path = Path(path)
    manifest = json.loads((path.parent / "manifest.json").read_text(encoding="utf-8"))
    expected = manifest["files"][path.name]
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("Observation checksum mismatch")
    data = json.loads(path.read_text(encoding="utf-8"))
    if data["schema_version"] != 1:
        raise ValueError("Unsupported export schema")
    for name, dataset in data["datasets"].items():
        if len(dataset["rows"]) != dataset["assigned"]:
            raise ValueError("Assigned rows were dropped")
        for row in dataset["rows"]:
            if set(row) != {"id", "operational_complete", "source_qualified", "grades", "routes", "costs_nano"}:
                raise ValueError("Unexpected exported fields")
            if type(row["operational_complete"]) is not bool:
                raise ValueError("Explicit operational status required")
            if row["source_qualified"] is not None and type(row["source_qualified"]) is not bool:
                raise ValueError("Source qualification must be Boolean or null")
            if set(row["grades"]) != set(dataset["regimes"]):
                raise ValueError("Every declared scoring regime required")
        for regime in dataset["regimes"]:
            validate(project(dataset, regime))
    return data, expected


def project(dataset, regime):
    return [{"id": r["id"], **r["grades"][regime], "routes": r["routes"],
             "costs_nano": r["costs_nano"]} for r in dataset["rows"]]


def compute(data, draws=10000, seed=310560):
    output = {"schema_version": 1, "draws": draws, "seed": seed,
              "cost_unit": "USD nanos", "actual_invoice_known": False,
              "random_count_matched_not_dollar_matched": True,
              "datasets": {}, "main_exhibit": []}
    for name, dataset in data["datasets"].items():
        main_indices = [i for i, r in enumerate(dataset["rows"])
                        if dataset["main_cohort"] == "all_assigned" or r["operational_complete"]]
        qualified = [i for i, r in enumerate(dataset["rows"]) if r["source_qualified"] is True]
        item = {"assigned": dataset["assigned"], "main_cohort_n": len(main_indices),
                "main_cohort_basis": dataset["main_cohort"],
                "operational_unknown_n": sum(not r["operational_complete"] for r in dataset["rows"]),
                "source_qualified_n": len(qualified) if name == "hitab" else None,
                "primary_regime": dataset["primary_regime"], "regimes": {}}
        for regime in dataset["regimes"]:
            rows = project(dataset, regime)
            main = [rows[i] for i in main_indices]
            full_policies = {p: summarize(rows, p) for p in POLICIES}
            main_policies = {p: summarize(main, p) for p in POLICIES}
            item["regimes"][regime] = {
                "all_assigned": full_policies, "main_cohort": main_policies,
                "random_all_assigned": {p: matched_random(rows, p, draws, seed) for p in ROUTES[1:]},
            }
            if name == "hitab":
                # Score qualification only. Policy costs and random masks still use all50.
                item["regimes"][regime]["source_qualified_outcomes"] = {
                    p: summarize([rows[i] for i in qualified], p)["outcomes"] for p in POLICIES}
            if regime == dataset["primary_regime"]:
                for policy, result in main_policies.items():
                    cost = result["cost"]
                    output["main_exhibit"].append({
                        "dataset": name, "regime": regime, "policy": policy,
                        "cost_and_routing_cohort_n": len(main),
                        "source_qualified_scoring_n": len(qualified) if name == "hitab" else None,
                        "confirmed_correct": result["outcomes"]["correct"],
                        "outcomes": result["outcomes"],
                        "sol_answers_selected": result["sol_answers_selected"],
                        "wrong_caught": result.get("format_valid", {}).get("wrong_caught"),
                        "wrong_rescues": result.get("wrong_rescues"),
                        "delivery_rescues": result.get("delivery_rescues"),
                        "regressions": result.get("regressions"),
                        "conservative_policy_cost_nano": cost["attributed_total_nano"],
                        "cost_components_nano": cost["components_identified_rows_nano"],
                        "unknown_cost_rows": cost["unknown_cost_rows"],
                    })
        output["datasets"][name] = item
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=HERE / "data/observations.json")
    parser.add_argument("--output", type=Path, default=HERE / "artifacts/exhibits.json")
    parser.add_argument("--draws", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=310560)
    args = parser.parse_args()
    data, digest = load_data(args.data)
    output = compute(data, args.draws, args.seed)
    output["observations_sha256"] = digest
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Wrote {args.output} ({len(output['main_exhibit'])} policy comparisons)")


if __name__ == "__main__":
    main()
