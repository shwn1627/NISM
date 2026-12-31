import re

from common import module_result

# Each rule is (id, category, weight, explanation, pattern).
RULES = [
    (
        "guaranteed_returns",
        "Guaranteed Returns",
        0.90,
        "Promises guaranteed or assured returns, which legitimate market-linked investments cannot guarantee.",
        r"\b(guarantee[sd]?|assured|certain|fixed)\b.{0,35}\b(returns?|profits?|income|gains?|200%|\d+%)\b|"
        r"\bguarantee[sd]?\s+\d{2,4}\s?%",
    ),
    (
        "unrealistic_returns",
        "Unrealistic Short-Term Returns",
        0.85,
        "Promises unusually high percentage returns over a short period or doubling of capital.",
        r"\b\d{2,4}\s?%\s*(returns?|profit|daily|per day|weekly|per week|monthly|per month|in\s+\d+\s+days?)|"
        r"double (your )?(money|investment)",
    ),
    (
        "daily_profit",
        "Daily Profit Guarantee",
        0.80,
        "Promises fixed or recurring daily income from trading or investing.",
        r"(?:₹|rs\.?|inr|\$)\s?\d{1,3}(?:,\d{3})+\+?\s*(?:daily|per day|every day)",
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
        0.50,
        "Uses time-pressure language to discourage independent verification.",
        r"\b(act now|hurry|last chance|today only|"
        r"offer ends|join today|don'?t miss)\b",
    ),
    (
        "limited_slots",
        "Limited-Slot Pressure",
        0.50,
        "Claims artificial scarcity to pressure a quick decision.",
        r"\b(limited (?:time|availability|slots|seats|spots)|only \d+ "
        r"(?:spots|slots|seats) left)\b",
    ),
    (
        "immediate_payment",
        "Immediate Payment Pressure",
        0.60,
        "Pressures the recipient to invest or transfer money immediately.",
        r"\b(?:invest|pay|deposit|transfer)(?:\s+(?:your|money|funds|amount))?\s+"
        r"(?:immediately|right now|now|today)\b",
    ),
    (
        "upfront_payment",
        "Upfront or Release Fee",
        0.70,
        "Requests advance fees to unlock, release, withdraw, or access funds.",
        r"\b(?:pay|send|transfer|deposit)\b.{0,50}\b"
        r"(?:advance|upfront|registration|processing|activation)?\s*"
        r"(?:fee|deposit|payment|funds?)\b.{0,50}\b"
        r"(?:unlock|release|withdraw|access|activate|receive)\b",
    ),
    (
        "regulatory_approval_claim",
        "Misleading Regulatory Claim",
        0.80,
        "Claims regulatory approval or endorsement as evidence for an investment promotion.",
        r"\b(?:SEBI|RBI|government|regulator)\b.{0,25}\b"
        r"(?:approved|guaranteed|certified|endorsed|verified|backed)\b|"
        r"\b(?:approved|guaranteed|certified|endorsed)\b.{0,25}\b"
        r"(?:by|from)\s+(?:SEBI|RBI|the regulator)\b",
    ),
    (
        "personal_account_payment",
        "Personal Account Payment",
        0.85,
        "Requests payment to a personal or private bank/UPI account.",
        r"\b(?:pay|send|transfer|deposit|wire)\b.{0,50}\b"
        r"(?:my|personal|private|individual)\s+(?:bank\s+|UPI\s+)?account\b",
    ),
    (
        "tips_group",
        "Private Messaging Group",
        0.50,
        "Directs prospective investors to a private WhatsApp or Telegram group.",
        r"\b(join|click|message).{0,45}(whatsapp|telegram|vip\s*group)|"
        r"\b(whatsapp|telegram)\s*(vip|tips|signals?)\b",
    ),
    (
        "ai_trading",
        "Unsubstantiated AI Trading Claim",
        0.60,
        "Claims automated AI or algorithmic trading generates effortless profits.",
        r"\b(a[il]|artificial intelligence|algo(rithmic)?)\s+"
        r"(trading|bot|software|signals?).{0,30}(profit|returns?|income|win|accurate)?",
    ),
]

COMPILED = [
    (rule_id, category, weight, explanation, re.compile(pattern, re.I))
    for rule_id, category, weight, explanation, pattern in RULES
]
NEGATION = re.compile(
    r"\b(?:do not|don't|does not|doesn't|is not|isn't|are not|aren't|will not|won't|"
    r"cannot|can't|no longer|not|never|no|without)\s+"
    r"(?:(?:offer\w*|provid\w*|promis\w*|guarantee\w*|claim\w*|advertis\w*|"
    r"sell\w*|describ\w*|market\w*|make|include|have|has|be|is|are|a|an|any|"
    r"necessarily|actually)\s+){0,2}$",
    re.I,
)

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
    for rule_id, category, weight, explanation, regex in COMPILED:
        for match in regex.finditer(text):
            sentence_start = max(
                text.rfind(mark, 0, match.start()) for mark in ".!?;\n"
            ) + 1
            prefix = text[max(sentence_start, match.start() - 80) : match.start()]
            if NEGATION.search(prefix):
                continue
            hits.append(
                {
                    "rule": rule_id,
                    "category": category,
                    "description": explanation,
                    "explanation": explanation,
                    "matched": match.group(0),
                    "risk_contribution": round(weight * 100),
                }
            )
            not_triggered *= 1 - weight
            break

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

    indicators = [
        f"[{hit['category']}] {hit['explanation']} (matched: \"{hit['matched']}\")"
        for hit in hits
    ]
    status = "suspicious" if risk >= 40 else "no_indicators"
    return module_result(
        "investment",
        status,
        indicators,
        risk=risk,
        limitations=LIMITATIONS,
        matches=hits,
    )
