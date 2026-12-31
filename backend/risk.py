"""Transparent risk engine. Weights are ILLUSTRATIVE (from the project dossier)
and must be calibrated on test examples. A check that did not run is never
counted as safe: the remaining weights are rescaled and the gap is reported."""

WEIGHTS = {"media": 0.0, "identity": 0.25, "investment": 0.25, "platform": 0.15}
RISK_CHECKS = tuple(key for key, weight in WEIGHTS.items() if weight > 0)
TOTAL_RISK_WEIGHT = sum(WEIGHTS[key] for key in RISK_CHECKS)
LEVELS = [(25, "low"), (50, "moderate"), (75, "elevated"), (101, "high")]
NOT_CHECKED = ("not_run", "not_applicable")


def level_for(score):
    for limit, name in LEVELS:
        if score < limit:
            return name


def aggregate(modules):
    used, missing = {}, []
    for key in RISK_CHECKS:
        m = modules.get(key)
        if m and m.get("risk") is not None and m["status"] not in NOT_CHECKED:
            used[key] = m
        else:
            reason = m["indicators"][0] if m and m.get("indicators") else "Not provided"
            missing.append({"module": key, "reason": reason})

    if not used:
        return {"risk_level": "insufficient_evidence", "score": None,
                "evidence_coverage": 0.0, "missing_checks": missing,
                "rules_triggered": [],
                "weights": WEIGHTS,
                "excluded_modules": ["media"],
                "summary": "No fraud-risk checks could run. Provide promotional text or a URL."}

    available_weight = sum(WEIGHTS[k] for k in used)
    coverage = round(available_weight / TOTAL_RISK_WEIGHT, 2)
    score = round(sum(WEIGHTS[k] * used[k]["risk"] for k in used) / available_weight)
    level, rules = level_for(score), []

    # rule 1: one very strong signal must not be diluted by other checks
    top = max(used, key=lambda k: used[k]["risk"])
    if used[top]["risk"] >= 85 and level in ("low", "moderate"):
        level = "elevated"
        rules.append(f"Escalated: '{top}' alone showed strong indicators "
                     f"(risk {used[top]['risk']}).")

    # rule 2: a low score based on little evidence is not "safe"
    if coverage < 0.4 and level == "low":
        level = "insufficient_evidence"
        rules.append("Low score with under 40% evidence coverage is not treated as low risk.")

    return {
        "risk_level": level,
        "score": score,
        "evidence_coverage": coverage,
        "missing_checks": missing,
        "rules_triggered": rules,
        "weights": WEIGHTS,
        "excluded_modules": ["media"],
        "summary": (f"Based on {len(used)} of {len(RISK_CHECKS)} fraud-risk checks "
                    f"({int(coverage * 100)}% of fraud-risk evidence; media is excluded). "
                    "Indicators only; this is not a finding of fraud."),
    }