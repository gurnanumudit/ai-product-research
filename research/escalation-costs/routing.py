"""Pure routing predicates for invented inputs; no calls, grading or task access.

The numerical replay uses the recorded masks, not this module. This small
implementation exposes the reviewed Boolean strategy and schema boundaries;
it is not the original collection harness or an evidence-quality validator.
"""
FIELDS = {"delivery_format_failure", "current_execution_failure",
          "unresolved_controller_rejection", "model_call_count",
          "prior_tool_failure_count", "controller_rejection_count"}
AXES = ("source_agreement", "answer_support")
VALUES = {"supported", "contradicted", "unverified"}
VERDICT_KEYS = {*AXES, "evidence", "reason", "ambiguities",
                "contract_amendments", "verification_limits"}
ANCHOR_KEYS = {"axis", "source_locator", "source_excerpt", "candidate_locator",
               "candidate_excerpt", "relation"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rule1(features):
    require(type(features) is dict and set(features) == FIELDS, "Exact operational fields required")
    for key in ("delivery_format_failure", "current_execution_failure", "unresolved_controller_rejection"):
        require(features[key] is None or type(features[key]) is bool, "Boolean or null required")
    for key, maximum in (("model_call_count", 8), ("prior_tool_failure_count", 7),
                         ("controller_rejection_count", 8)):
        value = features[key]
        require(value is None or (type(value) is int and 0 <= value <= maximum), "Invalid operational count")
    if any(value is None for value in features.values()):
        return None
    return (features["delivery_format_failure"] or features["current_execution_failure"]
            or features["unresolved_controller_rejection"] or features["model_call_count"] >= 8
            or features["prior_tool_failure_count"] > 0)


def validate_verdict(verdict):
    require(type(verdict) is dict and set(verdict) == VERDICT_KEYS, "Exact verifier schema required")
    for axis in AXES:
        require(type(verdict[axis]) is str and verdict[axis] in VALUES, "Unknown verdict axis")
    require(type(verdict["reason"]) is str and type(verdict["evidence"]) is list, "Reason and anchors required")
    for item in verdict["evidence"]:
        require(type(item) is dict and set(item) == ANCHOR_KEYS, "Exact paired-anchor schema required")
        require(all(type(v) is str for v in item.values()) and item["axis"] in AXES, "Invalid paired anchor")
    for axis in AXES:
        if verdict[axis] == "contradicted":
            require(any(item["axis"] == axis and all(item[k].strip() for k in ANCHOR_KEYS - {"axis"})
                        for item in verdict["evidence"]), "Contradiction requires nonblank paired evidence")
    for key in ("ambiguities", "contract_amendments", "verification_limits"):
        require(type(verdict[key]) is list and all(type(x) is str for x in verdict[key]), "String list required")


def choose_routes(features, verdict, self_request, *, operational_hold=False):
    """Return true=Sol, false=Luna, null=unknown for a complete checker pair.

    Incomplete/held pairs remain wholly unknown; this API does not adopt partial
    verifier or self-request results. Schema validation cannot establish that an
    anchor is truthful. The original runtime supplies trusted operational status.
    """
    require(type(operational_hold) is bool, "Trusted operational hold required")
    unknown = dict.fromkeys(("rule1", "narrow", "broad", "self_request"))
    if operational_hold or features is None or verdict is None or self_request is None:
        return unknown
    base = rule1(features)
    if base is None:
        return unknown
    validate_verdict(verdict)
    require(type(self_request) is dict and set(self_request) == {"escalate", "confidence_correct", "reason"},
            "Exact self-request schema required")
    require(type(self_request["escalate"]) is bool and type(self_request["confidence_correct"]) is int
            and 0 <= self_request["confidence_correct"] <= 100 and type(self_request["reason"]) is str,
            "Invalid self-request fields")
    contradiction = any(verdict[axis] == "contradicted" for axis in AXES)
    return {"rule1": base,
            "narrow": base or contradiction or verdict["answer_support"] == "unverified",
            "broad": base or contradiction or any(verdict[axis] == "unverified" for axis in AXES),
            "self_request": base or self_request["escalate"]}
