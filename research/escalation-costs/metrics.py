"""Portable numerical policy comparison; Python standard library only.

Inputs are accepted numerical judgments and frozen routing flags. This module
never generates answers, grades text, queries a model, or chooses an answer by
looking at its correctness.
"""
from collections import Counter
import random

STATES = ("correct", "wrong", "malformed", "nonanswer", "unknown")
ROUTES = ("rule1", "narrow", "broad", "self_request")
POLICIES = ("luna", *ROUTES, "sol")
ROLES = ("luna", "contract", "verifier", "self", "sol")
REQUIRED = {
    "luna": ("luna",), "sol": ("sol",), "rule1": ("luna",),
    "narrow": ("luna", "contract", "verifier"),
    "broad": ("luna", "contract", "verifier"),
    "self_request": ("luna", "self"), "random": ("luna",),
}


def validate(rows):
    if not rows or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Nonempty, unique numerical rows required")
    for row in rows:
        if set(row["routes"]) != set(ROUTES) or set(row["costs_nano"]) != set(ROLES):
            raise ValueError("Exact route and cost fields required")
        for role in ("luna", "sol"):
            if row[role]["state"] not in STATES:
                raise ValueError("Unknown judgment state")
            flag = row[role]["format_valid"]
            if flag is not None and type(flag) is not bool:
                raise ValueError("Format validity must be Boolean or null")
        for amount in row["costs_nano"].values():
            if amount is not None and (type(amount) is not int or amount < 0):
                raise ValueError("Costs must be nonnegative integer nanos or null")
        flags = row["routes"]
        if any(v is not None and type(v) is not bool for v in flags.values()):
            raise ValueError("Routes must be Boolean or null")
        if flags["rule1"] is True:
            if any(flags[k] is False for k in ROUTES[1:]):
                raise ValueError("Rule1 flags are mandatory in extended policies")
        if flags["narrow"] is True and flags["broad"] is False:
            raise ValueError("Broad must include narrow")


def fraction(a, b):
    return a / b if b else None


def selection(row, policy, flag):
    if policy in ("luna", "sol"):
        return row[policy]["state"]
    if flag is None:
        return "unknown"
    return row["sol" if flag else "luna"]["state"]


def row_cost(row, policy, flag):
    if policy not in ("luna", "sol") and flag is None:
        return None
    roles = list(REQUIRED[policy])
    if policy not in ("luna", "sol") and flag:
        roles.append("sol")
    amounts = {role: row["costs_nano"][role] for role in roles}
    return None if any(v is None for v in amounts.values()) else amounts


def detection(rows, flags, format_valid_only=False):
    wrong = {i for i, r in enumerate(rows) if r["luna"]["state"] == "wrong"
             and (not format_valid_only or r["luna"]["format_valid"] is True)}
    correct = {i for i, r in enumerate(rows) if r["luna"]["state"] == "correct"
               and (not format_valid_only or r["luna"]["format_valid"] is True)}
    selected = {i for i, f in enumerate(flags) if f is True}
    retained = {i for i, f in enumerate(flags) if f is False}
    missing = {i for i, f in enumerate(flags) if f is None}
    caught, false = len(wrong & selected), len(correct & selected)
    return {"wrong_n": len(wrong), "wrong_caught": caught,
            "wrong_missed": len(wrong & retained),
            "wrong_route_unknown": len(wrong & missing),
            "recall_lower": fraction(caught, len(wrong)),
            "correct_n": len(correct), "correct_false_flags": false,
            "false_flag_rate": fraction(false, len(correct)),
            "scorable_flagged": caught + false,
            "precision": fraction(caught, caught + false)}


def summarize(rows, policy, flags=None):
    if policy not in REQUIRED:
        raise ValueError("Unknown policy")
    if flags is None:
        flags = [r["routes"].get(policy) for r in rows]
    if len(flags) != len(rows):
        raise ValueError("Mask must cover every row")
    grades = [selection(r, policy, f) for r, f in zip(rows, flags)]
    counts = dict.fromkeys(STATES, 0)
    for state in grades:
        counts[state] += 1
    components = dict.fromkeys(ROLES, 0)
    missing_cost = 0
    for row, flag in zip(rows, flags):
        amounts = row_cost(row, policy, flag)
        if amounts is None:
            missing_cost += 1
        else:
            for role, amount in amounts.items():
                components[role] += amount
    known_cost = sum(components.values())
    total = known_cost if not missing_cost else None
    result = {
        "assigned": len(rows), "outcomes": counts,
        "confirmed_correct_share_of_assigned": fraction(counts["correct"], len(rows)),
        "cost": {"attributed_total_nano": total,
                 "identified_row_cost_nano": known_cost,
                 "unknown_cost_rows": missing_cost,
                 "components_identified_rows_nano": components,
                 "conservative_cost_per_confirmed_correct_nano":
                     fraction(total, counts["correct"]) if total is not None else None,
                 "actual_invoice_nano": None},
        "sol_answers_selected": len(rows) if policy == "sol" else 0 if policy == "luna"
            else sum(f is True for f in flags),
    }
    if policy in ("luna", "sol"):
        return result
    transitions = Counter(r["luna"]["state"] + "->" + state
                          for r, state in zip(rows, grades))
    result.update(
        escalated=sum(f is True for f in flags),
        retained=sum(f is False for f in flags),
        route_unknown=sum(f is None for f in flags),
        all_recognized=detection(rows, flags),
        format_valid=detection(rows, flags, True),
        wrong_rescues=transitions["wrong->correct"],
        delivery_rescues=transitions["nonanswer->correct"] + transitions["malformed->correct"],
        regressions=sum(transitions["correct->" + x] for x in ("wrong", "malformed", "nonanswer")),
        correct_to_unknown=transitions["correct->unknown"],
        transitions=dict(sorted(transitions.items())),
        nonanswer_flagged=sum(f is True and r["luna"]["state"] == "nonanswer" for r, f in zip(rows, flags)),
        malformed_flagged=sum(f is True and r["luna"]["state"] == "malformed" for r, f in zip(rows, flags)),
        unknown_flagged=sum(f is True and r["luna"]["state"] == "unknown" for r, f in zip(rows, flags)),
    )
    return result


def distribution(values):
    known = sorted(v for v in values if v is not None)
    n = len(known)
    return {"known_draws": n, "unknown_draws": len(values) - n,
            "mean": sum(known) / n if n else None,
            "q025": known[int((n - 1) * .025)] if n else None,
            "q975": known[int((n - 1) * .975)] if n else None}


def matched_random(rows, target, draws=10000, seed=310560):
    """Keep mandatory Rule1 flags, sample additions without using any grades."""
    if type(draws) is not int or draws <= 0 or target not in ROUTES[1:]:
        raise ValueError("Positive draw count and extended policy required")
    pool = [i for i, r in enumerate(rows) if type(r["routes"]["rule1"]) is bool]
    missing = [i for i in pool if type(rows[i]["routes"][target]) is not bool]
    if missing:
        return {"status": "unidentified_target_count", "eligible": len(pool),
                "target_route_unknown": len(missing), "distributions": None}
    mandatory = [i for i in pool if rows[i]["routes"]["rule1"]]
    optional = [i for i in pool if not rows[i]["routes"]["rule1"]]
    target_count = sum(rows[i]["routes"][target] for i in pool)
    if not len(mandatory) <= target_count <= len(pool):
        raise ValueError("Target excludes mandatory flags")
    rng = random.Random(seed)
    pool_set = set(pool)
    values = {k: [] for k in ("correct", "wrong_caught", "false_flags", "wrong_rescues", "regressions", "cost_nano")}
    frequency = [0] * len(rows)
    for _ in range(draws):
        selected = set(mandatory + rng.sample(optional, target_count - len(mandatory)))
        flags = [i in selected if i in pool_set else None for i in range(len(rows))]
        for i in selected:
            frequency[i] += 1
        result = summarize(rows, "random", flags)
        for key, value in (("correct", result["outcomes"]["correct"]),
                           ("wrong_caught", result["format_valid"]["wrong_caught"]),
                           ("false_flags", result["format_valid"]["correct_false_flags"]),
                           ("wrong_rescues", result["wrong_rescues"]),
                           ("regressions", result["regressions"]),
                           ("cost_nano", result["cost"]["attributed_total_nano"])):
            values[key].append(value)
    return {"status": "identified", "target": target, "draws": draws, "seed": seed,
            "eligible": len(pool), "excluded_operational": len(rows) - len(pool),
            "mandatory_rule1": len(mandatory), "target_routes": target_count,
            "count_matched_not_dollar_matched": True, "population_interval": False,
            "distributions": {k: distribution(v) for k, v in values.items()},
            "selection_counts": {row["id"]: n for row, n in zip(rows, frequency)}}
