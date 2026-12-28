import re
from common import module_result

# (rule_id, category, weight 0-1, plain-English explanation, regex pattern)
RULES = [
<<<<<<< HEAD
    ("guaranteed_returns", 0.90, "Fixed, guaranteed or assured returns claimed",
     r"\b(guarantee[sd]?|assured|certain|fixed)\b.{0,30}\b(returns?|profits?|income|gains?)\b"),
    ("risk_free", 0.85, "'Risk-free' or 'no loss' claim",
     r"\b(risk[- ]?free|zero risk|no risk|100% safe|no loss)\b"),
    ("unrealistic_returns", 0.80, "Unrealistically high returns promised",
     r"\b\d{2,4}\s?%\s*(daily|per day|weekly|per week|monthly|per month)|double (your )?(money|investment)"),
    ("urgency", 0.50, "Urgency or limited-time pressure",
     r"\b(limited (time|slots|seats)|act now|hurry|last chance|today only)\b"),
    ("immediate_payment", 0.60, "Immediate investment or payment pressure",
     r"\b(?:invest|pay|deposit|transfer)(?:\s+(?:your|money|funds|amount))?\s+"
     r"(?:immediately|right now|now|today)\b"),
    ("upfront_payment", 0.70, "Advance or release fees requested",
     r"\b(?:pay|send|transfer|deposit)\b.{0,50}\b(?:advance|upfront|registration|processing|activation)?\s*"
     r"(?:fee|deposit|payment|funds?)\b.{0,50}\b(?:unlock|release|withdraw|access|activate|receive)\b"),
    ("regulatory_approval_claim", 0.80, "Regulatory approval is claimed as a promotion signal",
     r"\b(?:SEBI|RBI|government|regulator)\b.{0,25}\b(?:approved|guaranteed|certified|endorsed)\b|"
     r"\b(?:approved|guaranteed|certified|endorsed)\b.{0,25}\b(?:by|from)\s+(?:SEBI|RBI|the regulator)\b"),
    ("personal_account_payment", 0.85, "Payment requested to a personal account",
     r"\b(?:pay|send|transfer|deposit|wire)\b.{0,50}\b(?:my|personal|private|individual)\s+"
     r"(?:bank\s+|UPI\s+)?account\b"),
    ("tips_group", 0.50, "Invitation to a private messaging group",
     r"\b(join|click).{0,40}(whatsapp|telegram|vip)\b"),
]

# compile each pattern once (re.I = ignore upper/lower case)
COMPILED = [(rid, w, desc, re.compile(p, re.I)) for rid, w, desc, p in RULES]
NEGATION = re.compile(
    r"\b(?:do not|don't|does not|doesn't|is not|isn't|are not|aren't|will not|won't|"
    r"cannot|can't|no longer|not|never|no|without)\s+"
    r"(?:(?:offer\w*|provid\w*|promis\w*|guarantee\w*|claim\w*|advertis\w*|"
    r"sell\w*|describ\w*|market\w*|make|include|have|has|be|is|are|a|an|any|"
    r"necessarily|actually)\s+){0,2}$",
    re.I,
)
=======
    (
        "guaranteed_returns",
        "Guaranteed Returns",
        0.90,
        "Promises guaranteed or assured returns, which legitimate market-linked investments cannot guarantee.",
        r"\b(guarantee[sd]?|assured|certain)\b.{0,35}\b(returns?|profits?|income|gains?|200%|\d+%)\b|\bguarantee[sd]?\s+\d{2,4}\s?%",
    ),
    (
        "unrealistic_returns",
        "Unrealistic Short-Term Returns",
        0.85,
        "Promises unusually high percentage returns over a short period or doubling of capital.",
        r"\b\d{2,4}\s?%\s*(returns?|profit|daily|per day|weekly|per week|monthly|per month|in\s+\d+\s+days?)|double (your )?(money|investment)",
    ),
    (
        "daily_profit",
        "Daily Profit Guarantee",
        0.80,
        "Promises fixed or recurring daily income from trading or investing.",
        r"(?:₹|rs\.?|inr|\$)?\s?\d{1,3}(?:,\d{3})+\+?\s*(?:daily|per day|every day)|daily (?:income|profits?|returns?|earnings?)",
    ),
    (
        "risk_free",
        "Zero-Risk Claim",
        0.85,
        "Claims zero risk or no possibility of loss, contradicting standard market risk.",
        r"\b(risk[- ]?free|zero risk|no risk|100% safe|no loss|zero loss)\b",
    ),
    (
        "urgency",
        "Artificial Urgency",
        0.55,
        "Uses time-pressure language to discourage independent verification.",
        r"\b(act now|hurry|last chance|today only|offer ends|join today|don'?t miss)\b",
    ),
    (
        "limited_slots",
        "Limited-Slot Pressure",
        0.55,
        "Claims artificial scarcity such as limited spots or seats to pressure quick action.",
        r"\b(limited (time|slots|seats|spots)|only \d+ (spots|slots|seats) left)\b",
    ),
    (
        "tips_group",
        "Private Messaging Group",
        0.60,
        "Directs prospective investors to private WhatsApp or Telegram VIP/tips groups.",
        r"\b(join|click|message).{0,45}(whatsapp|telegram|vip\s*group)|\b(whatsapp|telegram)\s*(vip|tips|signals?)\b",
    ),
    (
        "ai_trading",
        "Unsubstantiated AI Trading Claim",
        0.60,
        "Claims automated AI or algorithmic trading bots generate effortless or guaranteed profits.",
        r"\b(a[il]|artificial intelligence|algo(rithmic)?)\s+(trading|bot|software|signals?).{0,30}(profit|returns?|income|win|accurate)?",
    ),
    (
        "regulatory_misuse",
        "Misleading Regulatory Claim",
        0.70,
        "Claims regulatory approval or endorsement of returns (SEBI registration does not guarantee returns).",
        r"\b(sebi|rbi|government)\s+(approved|verified|guaranteed|backed|certified)\b",
    ),
]

COMPILED = [(rid, cat, w, desc, re.compile(p, re.I)) for rid, cat, w, desc, p in RULES]
>>>>>>> bc4ac29 (Updated UI, frontend and added OCR)

LIMITATIONS = [
    "Pattern rules can miss novel phrasing and can occasionally flag legitimate educational marketing.",
    "An indicator match is not proof of fraud; multiple signals must be evaluated in context.",
]


def analyze_text(text):
    text = (text or "").strip()
    if not text:
        return module_result(
            "investment",
            "not_run",
            ["No promotional text was provided."],
            limitations=LIMITATIONS,
        )

    hits = []
    not_triggered = 1.0
<<<<<<< HEAD
    for rid, weight, desc, rx in COMPILED:
        for match in rx.finditer(text):
            start = max(text.rfind(mark, 0, match.start()) for mark in ".!?;\n") + 1
            prefix = text[max(start, match.start() - 80):match.start()]
            if not NEGATION.search(prefix):
                hits.append({"rule": rid, "description": desc, "matched": match.group(0)})
                not_triggered *= (1 - weight)
                break
=======
    for rid, category, weight, desc, rx in COMPILED:
        m = rx.search(text)
        if m:
            hits.append(
                {
                    "rule": rid,
                    "category": category,
                    "description": desc,
                    "explanation": desc,
                    "matched": m.group(0),
                    "risk_contribution": round(weight * 100),
                }
            )
            not_triggered *= 1 - weight
>>>>>>> bc4ac29 (Updated UI, frontend and added OCR)

    risk = round(100 * (1 - not_triggered))

    if not hits:
        return module_result(
            "investment",
            "no_indicators",
            ["No suspicious claim patterns matched."],
            risk=5,
            limitations=LIMITATIONS,
            matches=[],
        )

    indicators = [f"[{h['category']}] {h['explanation']} (matched: \"{h['matched']}\")" for h in hits]
    status = "suspicious" if risk >= 40 else "no_indicators"
    return module_result(
        "investment",
        status,
        indicators,
        risk=risk,
        limitations=LIMITATIONS,
        matches=hits,
    )