import re
from common import module_result

# (rule id, weight 0-1, plain-English description, regex pattern)
RULES = [
    ("guaranteed_returns", 0.90, "Guaranteed or assured returns claimed",
     r"\b(guarantee[sd]?|assured|certain)\b.{0,30}\b(returns?|profits?|income|gains?)\b"),
    ("risk_free", 0.85, "'Risk-free' or 'no loss' claim",
     r"\b(risk[- ]?free|zero risk|no risk|100% safe|no loss)\b"),
    ("unrealistic_returns", 0.80, "Unrealistically high returns promised",
     r"\b\d{2,4}\s?%\s*(daily|per day|weekly|per week|monthly|per month)|double (your )?(money|investment)"),
    ("urgency", 0.50, "Urgency or limited-time pressure",
     r"\b(limited (time|slots|seats)|act now|hurry|last chance|today only)\b"),
    ("tips_group", 0.50, "Invitation to a private messaging group",
     r"\b(join|click).{0,40}(whatsapp|telegram|vip)\b"),
]

# compile each pattern once (re.I = ignore upper/lower case)
COMPILED = [(rid, w, desc, re.compile(p, re.I)) for rid, w, desc, p in RULES]

LIMITATIONS = [
    "Pattern rules can miss new wording and can flag legitimate marketing.",
    "A match is an indicator, not proof of fraud.",
]


def analyze_text(text):
    text = (text or "").strip()
    if not text:
        return module_result("investment", "not_run",
                             ["No promotional text was provided."],
                             limitations=LIMITATIONS)

    hits = []
    not_triggered = 1.0          # probability that "nothing here is suspicious"
    for rid, weight, desc, rx in COMPILED:
        m = rx.search(text)
        if m:
            hits.append({"rule": rid, "description": desc, "matched": m.group(0)})
            not_triggered *= (1 - weight)

    risk = round(100 * (1 - not_triggered))

    if not hits:
        return module_result("investment", "no_indicators",
                             ["No suspicious claim patterns matched."],
                             risk=5, limitations=LIMITATIONS, matches=[])

    indicators = [f"{h['description']} (matched: \"{h['matched']}\")" for h in hits]
    status = "suspicious" if risk >= 40 else "no_indicators"
    return module_result("investment", status, indicators,
                         risk=risk, limitations=LIMITATIONS, matches=hits)