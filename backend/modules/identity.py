import json
import re
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from common import module_result

REFERENCES_PATH = Path(__file__).with_name("identity_references.json")

LIMITATIONS = [
    "This check compares claims only with the local curated reference database; it does not search the web.",
    "Entity extraction uses conservative name and claim patterns; it is not general-purpose named-entity recognition.",
    "A missing reference is reported as unverified, not as evidence that an endorsement is false.",
    "Source URLs are recorded for traceability but are not fetched or checked for current accessibility.",
]

_RELATIONS = (
    ("endorsement", r"endors(?:e|es|ed|ing)"),
    ("association", r"(?:is|was)\s+(?:officially\s+)?associated\s+with|has\s+an?\s+association\s+with"),
    ("partnership", r"(?:is\s+)?(?:in\s+)?partnership\s+with|partner(?:s|ed|ing)?\s+with"),
    ("investment", r"invest(?:s|ed|ing)?\s+in"),
    ("recommendation", r"recommend(?:s|ed|ing)?"),
    ("brand_ambassadorship", r"(?:is|was|became|named)\s+(?:(?:an?|the)\s+)?(?:official\s+)?(?:brand\s+)?ambassador\s+for"),
)
_RELATION_REGEXES = [
    (claim_type, re.compile(pattern, re.IGNORECASE))
    for claim_type, pattern in _RELATIONS
]
_REVERSE_RELATIONS = (
    ("endorsement", r"(?:is\s+)?endorsed\s+by"),
    ("recommendation", r"(?:is\s+)?recommended\s+by|recommendation\s+(?:from|by)"),
)
_NAME_TOKEN = r"[A-Z][\w’'&.-]*"
_REGULATORY_INSTITUTIONS = (
    (
        "Securities and Exchange Board of India (SEBI)",
        ("sebi", "securities and exchange board of india"),
        "https://www.sebi.gov.in/",
    ),
    (
        "Reserve Bank of India (RBI)",
        ("rbi", "reserve bank of india"),
        "https://www.rbi.org.in/",
    ),
    (
        "National Stock Exchange of India (NSE)",
        ("nse", "nseindia"),
        "https://www.nseindia.com/",
    ),
    ("BSE India", ("bse", "bseindia"), "https://www.bseindia.com/"),
)
_REGULATORY_APPROVAL_RE = re.compile(
    r"\b(?P<institution>SEBI|RBI|NSE|BSE|government)\b.{0,35}\b"
    r"(?P<action>approved|verified|guaranteed|endorsed|certified|backed)\b|"
    r"\b(?P<reverse_action>approved|verified|certified|backed)\s+by\s+"
    r"(?P<reverse_institution>SEBI|RBI|NSE|BSE|the government)\b",
    re.IGNORECASE,
)
_BARE_REVERSE_CLAIM_RE = re.compile(
    rf"(?m)(?:^|(?<=[.!?;\n]))[ \t]*"
    rf"(?P<relation>endorsed|recommended|backed|promoted|featured)\s+by\s+"
    rf"(?P<name>{_NAME_TOKEN}(?:[ \t]+{_NAME_TOKEN}){{1,3}})",
    re.IGNORECASE,
)
_SOURCE_TYPES = {
    "official_website",
    "verified_public_statement",
    "authoritative_announcement",
}
_ENTITY_CANDIDATE_RE = re.compile(
    rf"\b({_NAME_TOKEN}(?:[ \t]+{_NAME_TOKEN}){{1,3}})\b"
)
_DESIGNATION_RE = re.compile(
    r"\b(?:(?:Chief|Senior|Lead|Head|Principal|Managing|Executive)\s+"
    r"(?:[A-Z][A-Za-z]{1,}\s+){0,2}"
    r"(?:Strategist|Analyst|Officer|Director|Partner|Advisor|Adviser|Trader|Manager|Consultant)"
    r"|CEO|CFO|CTO|COO|Founder|Co-Founder|Managing Director)\b"
)
_ORG_WORDS = {
    "capital", "fintech", "technology", "technologies", "ventures", "securities",
    "advisory", "advisors", "investment", "investments", "holdings", "group",
    "corporation", "corp", "limited", "ltd", "llp", "pvt", "inc", "bank",
    "fund", "finance", "financial", "global", "enterprise", "enterprises",
}
_IGNORE_WORDS = {
    "trading", "secret", "secrets", "revealed", "financial", "experience",
    "needed", "signal", "signals", "guaranteed", "guarantee", "success",
    "return", "returns", "profit", "profits", "daily", "risk", "zero", "free",
    "limited", "availability", "spots", "slots", "seats", "offer", "join",
    "wealth", "accelerator", "special", "register", "click", "visit", "instant",
    "crypto", "forex", "stock", "stocks", "market", "markets", "income",
    "bonus", "strategy", "system", "method", "course", "webinar", "exclusive",
    "official", "approved", "verified", "assured", "whatsapp", "telegram", "vip",
    "today", "only", "now", "hurry", "last", "chance", "money", "double",
    "fast", "easy", "smart", "bot", "sebi", "rbi", "nse", "bse", "founder",
    "director", "chief", "senior", "lead", "head", "principal", "managing",
    "executive", "strategist", "analyst", "officer", "partner", "advisor",
    "adviser", "trader", "manager", "consultant", "ceo", "cfo", "cto", "coo",
    "ai",
}


def _valid_source(source):
    if not isinstance(source, dict):
        return False
    source_id = source.get("id")
    title = source.get("title")
    url = source.get("url")
    source_type = source.get("source_type")
    checked = source.get("date_checked")
    if not (
        isinstance(source_id, str)
        and source_id.strip()
        and isinstance(title, str)
        and title.strip()
        and isinstance(url, str)
        and isinstance(source_type, str)
        and source_type in _SOURCE_TYPES
        and isinstance(checked, str)
    ):
        return False
    try:
        parsed = urlparse(url.strip())
        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.netloc)
            and date.fromisoformat(checked).isoformat() == checked
        )
    except ValueError:
        return False


def _load_references():
    limitations = []
    try:
        with REFERENCES_PATH.open(encoding="utf-8") as reference_file:
            data = json.load(reference_file)
    except (OSError, UnicodeError, json.JSONDecodeError) as err:
        return [], {}, [f"Trusted references could not be loaded: {err}"]

    if not isinstance(data, dict) or not isinstance(data.get("references"), list):
        return [], {}, ["Trusted reference data must be an object with a references list."]

    references = []
    sources_by_id = {}
    for index, record in enumerate(data["references"]):
        if (
            not isinstance(record, dict)
            or not isinstance(record.get("name"), str)
            or not record["name"].strip()
        ):
            limitations.append(
                f"Reference entry {index + 1} was skipped because it has no valid name."
            )
            continue

        name = record["name"].strip()
        aliases = record.get("aliases", [])
        if not isinstance(aliases, list):
            aliases = []
            limitations.append(f"Aliases for {name} were ignored because they are malformed.")
        names = [name]
        names.extend(alias.strip() for alias in aliases if isinstance(alias, str) and alias.strip())

        sources = {}
        raw_sources = record.get("sources", [])
        if not isinstance(raw_sources, list):
            raw_sources = []
            limitations.append(f"Sources for {name} were ignored because they are malformed.")
        for source in raw_sources:
            if not _valid_source(source):
                limitations.append(
                    f"A source for {name} was skipped because required fields are invalid."
                )
                continue
            sources[source["id"]] = {
                "title": source["title"].strip(),
                "url": source["url"].strip(),
                "source_type": source["source_type"],
                "date_checked": source["date_checked"],
            }
        sources_by_id.update(sources)

        def valid_claims(field):
            value = record.get(field)
            if not isinstance(value, list):
                if value is not None:
                    limitations.append(f"{field} for {name} was ignored because it is malformed.")
                return []
            claims = []
            for claim in value:
                if (
                    isinstance(claim, dict)
                    and claim.get("type") in {kind for kind, _ in _RELATIONS}
                    and isinstance(claim.get("target"), str)
                    and claim["target"].strip()
                    and isinstance(claim.get("source_ids"), list)
                ):
                    claims.append(claim)
                else:
                    limitations.append(
                        f"An entry in {field} for {name} was ignored because it is malformed."
                    )
            return claims

        references.append(
            {
                "name": name,
                "names": list(dict.fromkeys(names)),
                "verified_claims": valid_claims("verified_claims"),
                "contradicted_claims": valid_claims("contradicted_claims"),
                "sources": sources,
            }
        )
    return references, sources_by_id, limitations


def _normalize(value):
    value = value.strip().strip("\"'“”‘’.,;:!?")
    value = re.sub(r"^(?:our|the|a|an)\s+", "", value, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", value).casefold()


def _target_from_tail(value):
    continuation = (
        r"\s+(?:and|but)\s+(?=(?:[A-Z][\w’'&.-]*\s+)?"
        r"(?:endors|recommend|partner|invest|is\s+associated|was\s+associated))"
    )
    value = re.split(continuation, value, maxsplit=1, flags=re.IGNORECASE)[0]
    return value.strip().strip("\"'“”‘’.,;:!?")


def _claims_from_tail(person, claim_type, tail, full_text):
    claims = []
    target = _target_from_tail(tail)
    if target:
        claims.append(
            {"person": person, "type": claim_type, "target": target, "text": full_text.strip()}
        )

    alternatives = "|".join(f"(?:{pattern})" for _, pattern in _RELATIONS)
    continuation = re.compile(
        rf"\s+(?:and|but)\s+(?P<relation>{alternatives})\s+"
        r"(?P<target>[^.!?;\n]+)",
        re.IGNORECASE,
    )
    for match in continuation.finditer(tail):
        relation = match.group("relation")
        next_type = next(
            kind for kind, expression in _RELATION_REGEXES
            if expression.fullmatch(relation)
        )
        next_target = _target_from_tail(match.group("target"))
        if next_target:
            claims.append(
                {
                    "person": person,
                    "type": next_type,
                    "target": next_target,
                    "text": f"{person} {relation} {next_target}",
                }
            )
    return claims


def _find_forward_claims(text, entity_name, canonical_name):
    entity = rf"(?<!\w){re.escape(entity_name)}(?!\w)"
    for claim_type, relation in _RELATION_REGEXES:
        pattern = re.compile(
            rf"{entity}(?:['’]s)?[ \t]+(?:has[ \t]+|had[ \t]+)?{relation}[ \t]+"
            r"(?P<target>[^.!?;\n]+)",
            re.IGNORECASE,
        )
        for match in pattern.finditer(text):
            yield from _claims_from_tail(
                canonical_name, claim_type, match.group("target"), match.group(0)
            )


def _find_unknown_forward_claims(text):
    alternatives = "|".join(f"(?i:{pattern})" for _, pattern in _RELATIONS)
    pattern = re.compile(
        rf"(?m)(?:^|(?<=[.!?;\n]))[ \t]*(?P<name>{_NAME_TOKEN}(?:[ \t]+{_NAME_TOKEN}){{0,3}})"
        rf"[ \t]+(?:has[ \t]+|had[ \t]+)?(?P<relation>{alternatives})[ \t]+"
        r"(?P<target>[^.!?;\n]+)"
    )
    claims = []
    for match in pattern.finditer(text):
        relation = match.group("relation")
        claim_type = next(
            kind for kind, expression in _RELATION_REGEXES
            if expression.fullmatch(relation)
        )
        claims.extend(
            _claims_from_tail(
                match.group("name").strip(),
                claim_type,
                match.group("target"),
                match.group(0),
            )
        )
    return claims


def _find_reverse_claims(text):
    claims = []
    for claim_type, relation in _REVERSE_RELATIONS:
        pattern = re.compile(
            rf"(?m)(?:^|(?<=[.!?;\n]))[ \t]*(?P<target>[^.!?;\n]+?)[ \t]+"
            rf"(?i:{relation})[ \t]+(?P<name>{_NAME_TOKEN}(?:[ \t]+{_NAME_TOKEN}){{0,3}})"
            r"(?=$|[\s,.!?;])"
        )
        for match in pattern.finditer(text):
            target = re.sub(r"\s+(?:is|was)$", "", match.group("target").strip(), flags=re.I)
            if target:
                claims.append(
                    {
                        "person": match.group("name").strip(),
                        "type": claim_type,
                        "target": target,
                        "text": match.group(0).strip(),
                    }
                )
    return claims


def _evidence_for_claim(reference, claim, field):
    for supported in reference[field]:
        if (
            supported["type"] != claim["type"]
            or _normalize(supported["target"]) != _normalize(claim["target"])
        ):
            continue
        evidence = [
            reference["sources"][source_id]
            for source_id in supported["source_ids"]
            if isinstance(source_id, str) and source_id in reference["sources"]
        ]
        if evidence:
            return evidence
    return []


def _claim_result(claim, references):
    matched = [
        reference
        for reference in references
        if any(_normalize(claim["person"]) == _normalize(name) for name in reference["names"])
    ]
    if not matched:
        return {**claim, "status": "unverified", "sources": []}
    if len(matched) > 1:
        return {
            **claim,
            "status": "unverified",
            "sources": [],
            "reason": "ambiguous_reference_name",
        }

    reference = matched[0]
    evidence = _evidence_for_claim(reference, claim, "contradicted_claims")
    if evidence:
        return {**claim, "person": reference["name"], "status": "inconsistent", "sources": evidence}
    evidence = _evidence_for_claim(reference, claim, "verified_claims")
    if evidence:
        return {**claim, "person": reference["name"], "status": "verified", "sources": evidence}
    return {**claim, "person": reference["name"], "status": "unverified", "sources": []}


def _classify_candidate(candidate):
    words = candidate.split()
    lowered = [word.casefold() for word in words]
    if _DESIGNATION_RE.fullmatch(candidate) or any(word in _IGNORE_WORDS for word in lowered):
        return "ignore"
    if any(word in _ORG_WORDS for word in lowered):
        return "organisation"
    return "person" if 2 <= len(words) <= 3 else "ignore"


def analyze_identity(text: str = "") -> dict:
    """Check explicit identity and endorsement claims against curated references."""
    text = text.strip() if isinstance(text, str) else ""
    if not text:
        return module_result(
            "identity",
            "not_run",
            ["No promotional text was provided."],
            limitations=LIMITATIONS,
            matches=[],
            identified_people=[],
            identified_designations=[],
            identified_organisations=[],
            institutions_mentioned=[],
            claimed_associations=[],
            claimed_relationships=[],
        )

    references, _, data_limitations = _load_references()
    people = []
    organisations = []
    for match in _ENTITY_CANDIDATE_RE.finditer(text):
        candidate = " ".join(match.group(1).split())
        kind = _classify_candidate(candidate)
        target = people if kind == "person" else organisations if kind == "organisation" else None
        if target is not None and candidate not in target:
            target.append(candidate)
    designations = list(dict.fromkeys(match.group(0) for match in _DESIGNATION_RE.finditer(text)))
    primary_org = organisations[0] if organisations else None

    institutions_mentioned = []
    institution_sources = []
    for name, aliases, url in _REGULATORY_INSTITUTIONS:
        if any(re.search(rf"\b{re.escape(alias)}\b", text, re.IGNORECASE) for alias in aliases):
            institutions_mentioned.append(name)
            institution_sources.append({"name": name, "url": url})

    claims = []
    known_mentions = []
    for reference in references:
        for alias in reference["names"]:
            if re.search(rf"(?<!\w){re.escape(alias)}(?!\w)", text, re.IGNORECASE):
                known_mentions.append(reference["name"])
                claims.extend(_find_forward_claims(text, alias, reference["name"]))
    claims.extend(_find_unknown_forward_claims(text))
    claims.extend(_find_reverse_claims(text))
    for match in _BARE_REVERSE_CLAIM_RE.finditer(text):
        person = match.group("name").strip()
        claims.append(
            {
                "person": person,
                "type": "brand_endorsement",
                "target": primary_org or "the promotion",
                "text": match.group(0).strip(),
            }
        )

    unique_claims = []
    seen = set()
    for claim in claims:
        key = (claim["person"].casefold(), claim["type"], _normalize(claim["target"]))
        if key not in seen:
            seen.add(key)
            unique_claims.append(claim)

    results = [_claim_result(claim, references) for claim in unique_claims]
    relationships = []
    date_checked = datetime.now(timezone.utc).date().isoformat()
    for result in results:
        relationships.append(
            {
                "entity": result["person"],
                "person": result["person"],
                "organisation": result["target"],
                "relationship_type": result["type"],
                "claim": result["text"],
                "status": result["status"],
                "supporting_source": result["sources"][0] if result["sources"] else None,
                "date_checked": date_checked,
                "explanation": (
                    "This explicit claim was compared with the local trusted references."
                ),
            }
        )

    for match in _REGULATORY_APPROVAL_RE.finditer(text):
        institution = match.group("institution") or match.group("reverse_institution")
        institution_name = next(
            (
                name
                for name, aliases, _ in _REGULATORY_INSTITUTIONS
                if institution
                and any(alias.casefold() == institution.casefold() for alias in aliases)
            ),
            "Regulatory Institution",
        )
        claim_text = match.group(0).strip()
        relationships.append(
            {
                "entity": institution_name,
                "person": None,
                "organisation": primary_org or institution_name,
                "relationship_type": "regulatory_approval",
                "claim": claim_text,
                "status": "unverified",
                "supporting_source": None,
                "date_checked": date_checked,
                "explanation": (
                    "No official registry confirmation is available for this approval claim."
                ),
            }
        )

    explicit_people = {result["person"] for result in results}
    for person in people:
        if person in explicit_people and not designations:
            continue
        if person in known_mentions and not designations and not primary_org:
            continue
        if not designations and not primary_org and (person in explicit_people or person in known_mentions):
            continue

        designation = designations[0] if designations else None
        if designation and primary_org:
            claim_text = f"{person} — {designation}, {primary_org}"
        elif designation:
            claim_text = f"{person} — {designation}"
        elif primary_org:
            claim_text = f"{person} affiliated with {primary_org}"
        else:
            claim_text = f"Named individual: {person}"
        relationships.append(
            {
                "entity": person,
                "person": person,
                "organisation": primary_org,
                "relationship_type": "employment_affiliation",
                "claim": claim_text,
                "status": "unverified",
                "supporting_source": None,
                "date_checked": date_checked,
                "explanation": (
                    "This claimed professional association is not confirmed in trusted references."
                ),
            }
        )

    if not unique_claims and not relationships:
        names = list(dict.fromkeys(known_mentions))
        if names:
            indicators = [
                "No endorsement or association claim was detected; a name alone is not evidence of endorsement."
            ]
        elif institutions_mentioned:
            indicators = [
                "Regulatory institution mention(s) alone do not imply endorsement or approval."
            ]
        else:
            indicators = ["No relevant identity association claim was detected."]
        return module_result(
            "identity",
            "not_run",
            indicators,
            limitations=LIMITATIONS + data_limitations,
            sources=institution_sources,
            matches=[{"name": name, "status": "not_run", "claims": []} for name in names],
            identified_people=people,
            identified_designations=designations,
            identified_organisations=organisations,
            institutions_mentioned=institutions_mentioned,
            claimed_associations=[],
            claimed_relationships=[],
        )

    missing_references = not references
    has_unverified_reverse_claim = any(
        claim["type"] == "brand_endorsement" for claim in unique_claims
    )
    if missing_references and not has_unverified_reverse_claim and not any(
        relationship["relationship_type"] == "employment_affiliation"
        for relationship in relationships
    ):
        matches = [
            {
                "name": claim["person"],
                "status": "not_run",
                "claims": [{**claim, "status": "not_run", "sources": []}],
            }
            for claim in unique_claims
        ]
        return module_result(
            "identity",
            "not_run",
            ["Association claims were detected, but no usable trusted reference records are available."],
            limitations=LIMITATIONS + data_limitations,
            sources=institution_sources,
            matches=matches,
            identified_people=people,
            identified_designations=designations,
            identified_organisations=organisations,
            institutions_mentioned=institutions_mentioned,
            claimed_associations=[claim["text"] for claim in unique_claims],
            claimed_relationships=relationships,
        )

    if missing_references:
        results = [
            {**claim, "status": "unverified", "sources": []}
            for claim in unique_claims
        ]

    matches = []
    for name in dict.fromkeys(result["person"] for result in results):
        person_claims = [result for result in results if result["person"] == name]
        status = (
            "inconsistent" if any(item["status"] == "inconsistent" for item in person_claims)
            else "unverified" if any(item["status"] == "unverified" for item in person_claims)
            else "verified"
        )
        matches.append({"name": name, "status": status, "claims": person_claims})

    statuses = [result["status"] for result in results]
    if any(item["relationship_type"] == "regulatory_approval" for item in relationships):
        status, risk = "unverified", 35
    elif "inconsistent" in statuses:
        status, risk = "inconsistent", 75
    elif "unverified" in statuses or any(
        relationship["status"] == "unverified" for relationship in relationships
    ):
        status, risk = "unverified", 35
    else:
        status, risk = "verified", 5

    indicators = [
        f"{result['person']} has a {result['type'].replace('_', ' ')} claim about "
        f"{result['target']!r}: {result['status']}."
        for result in results
    ]
    indicators.extend(
        f"[{relationship['relationship_type']}] {relationship['claim']} — "
        f"{relationship['status']}."
        for relationship in relationships
        if relationship["relationship_type"] == "regulatory_approval"
        or relationship["relationship_type"] == "employment_affiliation"
    )
    if institutions_mentioned and not any(
        relationship["relationship_type"] == "regulatory_approval"
        for relationship in relationships
    ):
        indicators.append(
            f"Regulatory institution(s) mentioned ({', '.join(institutions_mentioned)}) — "
            "mention alone does not imply endorsement or approval."
        )
    if any(result.get("reason") == "ambiguous_reference_name" for result in results):
        indicators.append(
            "A matching name occurs in multiple reference records, so the claim was not attributed to either entity."
        )
    if status == "unverified":
        indicators.append(
            "Unverified means no matching supported reference was found; it does not mean the claim is false."
        )
    if status == "inconsistent":
        indicators.append("At least one specific claim conflicts with a directly relevant trusted reference.")

    cited_sources = []
    for result in results:
        for source in result["sources"]:
            if source not in cited_sources:
                cited_sources.append(source)
    cited_sources.extend(
        source for source in institution_sources if source not in cited_sources
    )

    return module_result(
        "identity",
        status,
        indicators,
        risk=risk,
        limitations=LIMITATIONS + data_limitations,
        sources=cited_sources,
        matches=matches,
        identified_people=people,
        identified_designations=designations,
        identified_organisations=organisations,
        institutions_mentioned=institutions_mentioned,
        claimed_associations=[
            relationship["claim"] for relationship in relationships
        ],
        claimed_relationships=relationships,
    )
