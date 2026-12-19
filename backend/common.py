def module_result(name, status, indicators=None, risk=None, confidence=None,
                  sources=None, limitations=None, **extra):
    """Standard shape returned by every analysis module.
    risk: 0-100 contribution to the overall score, or None if the check did not run."""
    result = {
        "module": name,
        "status": status,
        "indicators": indicators or [],
        "risk": risk,
        "confidence": confidence,
        "sources": sources or [],
        "limitations": limitations or [],
    }
    result.update(extra)
    return result