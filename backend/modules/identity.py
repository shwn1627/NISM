<<<<<<< HEAD
"""Conservative identity-association checks against a local, curated database."""

import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

from common import module_result

REFERENCES_PATH = Path(__file__).with_name("identity_references.json")

LIMITATIONS = [
    "This check compares claims only with the local curated reference database; it does not search the web.",
    "Entity extraction uses listed names and conservative name patterns in claim forms; it is not general-purpose named-entity recognition.",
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
    (claim_type, re.compile(rf"(?:{pattern})", re.IGNORECASE))
    for claim_type, pattern in _RELATIONS
]
_REVERSE_RELATIONS = (
    ("endorsement", r"(?:is\s+)?endorsed\s+by"),
    ("recommendation", r"(?:is\s+)?recommended\s+by|recommendation\s+(?:from|by)"),
)
_SOURCE_TYPES = {
    "official_website",
    "verified_public_statement",
    "authoritative_announcement",
}
_NAME_TOKEN = r"[A-Z][\w’'&.-]*"


def _load_references():
    """Return usable records, indexed sources, and any data-quality limitations."""
    limitations = []
    try:
        with REFERENCES_PATH.open(encoding="utf-8") as reference_file:
            data = json.load(reference_file)
    except (OSError, UnicodeError, json.JSONDecodeError) as err:
        return [], {}, [f"Trusted references could not be loaded: {err}"]

    if not isinstance(data, dict) or not isinstance(data.get("references"), list):
        return [], {}, ["Trusted reference data must be an object with a references list."]

    references = []
    all_sources = {}
    for index, record in enumerate(data["references"]):
        if not isinstance(record, dict) or not isinstance(record.get("name"), str) or not record["name"].strip():
            limitations.append(f"Reference entry {index + 1} was skipped because it has no valid name.")
            continue

        aliases = record.get("aliases", [])
        if not isinstance(aliases, list):
            aliases = []
            limitations.append(f"Aliases for {record['name'].strip()} were ignored because they are malformed.")
        names = [record["name"].strip()]
        names.extend(alias.strip() for alias in aliases if isinstance(alias, str) and alias.strip())

        sources = {}
        raw_sources = record.get("sources", [])
        if not isinstance(raw_sources, list):
            raw_sources = []
            limitations.append(f"Sources for {record['name'].strip()} were ignored because they are malformed.")
        for source in raw_sources:
            if not isinstance(source, dict) or not _valid_source(source):
                limitations.append(f"A source for {record['name'].strip()} was skipped because required fields are invalid.")
                continue
            sources[source["id"]] = {
                "title": source["title"].strip(),
                "url": source["url"].strip(),
                "source_type": source["source_type"],
                "date_checked": source["date_checked"],
            }
        all_sources.update(sources)

        references.append({
            "name": record["name"].strip(),
            "names": list(dict.fromkeys(names)),
            "verified_claims": _valid_claim_list(record.get("verified_claims"), "verified_claims",
                                                  record["name"].strip(), limitations),
            "contradicted_claims": _valid_claim_list(record.get("contradicted_claims"), "contradicted_claims",
                                                      record["name"].strip(), limitations),
            "sources": sources,
        })

    return references, all_sources, limitations


def _valid_source(source):
    source_id = source.get("id")
    title = source.get("title")
    url = source.get("url")
    source_type = source.get("source_type")
    checked = source.get("date_checked")
    if not (isinstance(source_id, str) and source_id.strip()
            and isinstance(title, str) and title.strip()
            and isinstance(url, str) and isinstance(source_type, str)
            and source_type in _SOURCE_TYPES and isinstance(checked, str)):
        return False
    try:
        parsed = urlparse(url.strip())
    except ValueError:
        return False
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return False
    try:
        if date.fromisoformat(checked).isoformat() != checked:
            return False
    except ValueError:
        return False
    return True


def _valid_claim_list(value, field, person, limitations):
    if not isinstance(value, list):
        if value is not None:
            limitations.append(f"{field} for {person} was ignored because it is malformed.")
        return []
    claims = []
    for claim in value:
        if (isinstance(claim, dict)
                and isinstance(claim.get("type"), str)
                and claim["type"] in {kind for kind, _ in _RELATIONS}
                and isinstance(claim.get("target"), str)
                and claim["target"].strip()
                and isinstance(claim.get("source_ids"), list)):
            claims.append(claim)
        else:
            limitations.append(f"An entry in {field} for {person} was ignored because it is malformed.")
    return claims


def _normalize(value):
    value = value.strip().strip("\"'“”‘’.,;:!?")
    value = re.sub(r"^(?:our|the|a|an)\s+", "", value, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", value).casefold()


def _target_from_tail(value):
    next_claim = r"\s+(?:and|but)\s+(?=(?:[A-Z][\w’'&.-]*\s+)?(?:endors|recommend|partner|invest|is\s+associated|was\s+associated))"
    value = re.split(next_claim, value, maxsplit=1, flags=re.IGNORECASE)[0]
    return value.strip().strip("\"'“”‘’.,;:!?")


def _claims_from_tail(person, claim_type, tail, full_text):
    claims = []
    target = _target_from_tail(tail)
    if target:
        claims.append({
            "person": person,
            "type": claim_type,
            "target": target,
            "text": full_text.strip(),
        })

    relation_alternatives = "|".join(f"(?:{pattern})" for _, pattern in _RELATIONS)
    continuation_pattern = re.compile(
        rf"\s+(?:and|but)\s+(?P<relation>{relation_alternatives})\s+"
        rf"(?P<target>[^.!?;\n]+)",
        re.IGNORECASE,
    )
    for match in continuation_pattern.finditer(tail):
        relation_text = match.group("relation")
        next_type = next(kind for kind, relation in _RELATION_REGEXES
                         if relation.fullmatch(relation_text))
        target = _target_from_tail(match.group("target"))
        if target:
            claims.append({
                "person": person,
                "type": next_type,
                "target": target,
                "text": f"{person} {relation_text} {target}",
            })
    return claims


def _find_forward_claims(text, entity_name, canonical_name):
    escaped = rf"(?<!\w){re.escape(entity_name)}(?!\w)"
    for claim_type, relation in _RELATION_REGEXES:
        pattern = re.compile(rf"{escaped}(?:['’]s)?\s+(?:has\s+|had\s+)?{relation}\s+(?P<target>[^.!?;\n]+)",
                             re.IGNORECASE)
        for match in pattern.finditer(text):
            yield from _claims_from_tail(canonical_name, claim_type, match.group("target"), match.group(0))


def _find_unknown_forward_claims(text):
    relation_alternatives = "|".join(f"(?i:{pattern})" for _, pattern in _RELATIONS)
    pattern = re.compile(
        rf"(?m)(?:^|(?<=[.!?;\n]))\s*(?P<name>{_NAME_TOKEN}(?:\s+{_NAME_TOKEN}){{0,3}})"
        rf"\s+(?:has\s+|had\s+)?(?P<relation>{relation_alternatives})\s+(?P<target>[^.!?;\n]+)"
    )
    claims = []
    for match in pattern.finditer(text):
        relation_text = match.group("relation")
        claim_type = next(kind for kind, relation in _RELATION_REGEXES
                          if relation.fullmatch(relation_text))
        claims.extend(_claims_from_tail(match.group("name").strip(), claim_type,
                                        match.group("target"), match.group(0)))
    return claims


def _find_reverse_claims(text):
    claims = []
    for claim_type, relation in _REVERSE_RELATIONS:
        pattern = re.compile(
            rf"(?m)(?:^|(?<=[.!?;\n]))\s*(?P<target>[^.!?;\n]+?)\s+"
            rf"(?i:{relation})\s+(?P<name>{_NAME_TOKEN}(?:\s+{_NAME_TOKEN}){{0,3}})(?=$|[\s,.!?;])"
        )
        for match in pattern.finditer(text):
            target = re.sub(r"\s+(?:is|was)$", "", match.group("target").strip(), flags=re.IGNORECASE)
            if target:
                claims.append({
                    "person": match.group("name").strip(),
                    "type": claim_type,
                    "target": target,
                    "text": match.group(0).strip(),
                })
    return claims


def _evidence_for_claim(reference, claim, sources_by_id, field):
    for supported in reference[field]:
        if (supported["type"] != claim["type"]
                or _normalize(supported["target"]) != _normalize(claim["target"])):
            continue
        evidence = [
            reference["sources"][source_id]
            for source_id in supported["source_ids"]
            if isinstance(source_id, str) and source_id in reference["sources"]
            and source_id in sources_by_id
        ]
        if evidence:
            return evidence
    return []


def _claim_result(claim, references, sources_by_id):
    matched_references = [
        reference for reference in references
        if any(_normalize(claim["person"]) == _normalize(name) for name in reference["names"])
    ]
    if not matched_references:
        return {**claim, "status": "unverified", "sources": []}
    if len(matched_references) > 1:
        return {**claim, "status": "unverified", "sources": [], "reason": "ambiguous_reference_name"}
    matched_reference = matched_references[0]

    evidence = _evidence_for_claim(matched_reference, claim, sources_by_id, "contradicted_claims")
    if evidence:
        return {**claim, "person": matched_reference["name"], "status": "inconsistent",
                "sources": evidence}

    evidence = _evidence_for_claim(matched_reference, claim, sources_by_id, "verified_claims")
    if evidence:
        return {**claim, "person": matched_reference["name"], "status": "verified",
                "sources": evidence}
    return {**claim, "person": matched_reference["name"], "status": "unverified", "sources": []}


def analyze_identity(text):
    """Compare explicit association claims in text with locally curated references."""
    text = text.strip() if isinstance(text, str) else ""
    if not text:
        return module_result(
            "identity", "not_run", ["No promotional text was provided."],
            limitations=LIMITATIONS,
        )

    references, sources_by_id, data_limitations = _load_references()
    known_mentions = []
    claims = []
    for reference in references:
        for alias in reference["names"]:
            if re.search(rf"(?<!\w){re.escape(alias)}(?!\w)", text, re.IGNORECASE):
                known_mentions.append(reference["name"])
                claims.extend(_find_forward_claims(text, alias, reference["name"]))

    claims.extend(_find_unknown_forward_claims(text))
    claims.extend(_find_reverse_claims(text))
    unique_claims = []
    seen = set()
    for claim in claims:
        key = (claim["person"].casefold(), claim["type"], _normalize(claim["target"]))
        if key not in seen:
            seen.add(key)
            unique_claims.append(claim)

    matches = []
    if not unique_claims:
        names = list(dict.fromkeys(known_mentions))
        if names:
            indicators = [
                "No endorsement or association claim was detected; a person's or organisation's name alone is not evidence of endorsement."
            ]
            matches = [{"name": name, "status": "not_run", "claims": []} for name in names]
        else:
            indicators = ["No relevant identity association claim was detected."]
        return module_result(
            "identity", "not_run", indicators, limitations=LIMITATIONS + data_limitations,
            matches=matches,
        )

    if not references:
        matches = [{
            "name": claim["person"],
            "status": "not_run",
            "claims": [{**claim, "status": "not_run", "sources": []}],
        } for claim in unique_claims]
        return module_result(
            "identity", "not_run",
            ["Association claim(s) were detected, but no usable trusted reference records are available."],
            limitations=LIMITATIONS + data_limitations,
            matches=matches,
        )

    claim_results = [
        _claim_result(claim, references, sources_by_id)
        for claim in unique_claims
    ]
    for name in dict.fromkeys(result["person"] for result in claim_results):
        person_claims = [result for result in claim_results if result["person"] == name]
        person_status = (
            "inconsistent" if any(item["status"] == "inconsistent" for item in person_claims)
            else "unverified" if any(item["status"] == "unverified" for item in person_claims)
            else "verified"
        )
        matches.append({"name": name, "status": person_status, "claims": person_claims})

    statuses = [result["status"] for result in claim_results]
    if "inconsistent" in statuses:
        status, risk = "inconsistent", 75
    elif "unverified" in statuses:
        status, risk = "unverified", 35
    else:
        status, risk = "verified", 5

    indicators = [
        f"{item['person']} is associated with a {item['type'].replace('_', ' ')} claim about "
        f"{item['target']!r}: {item['status']}."
        for item in claim_results
    ]
    if any(item.get("reason") == "ambiguous_reference_name" for item in claim_results):
        indicators.append("A matching name occurs in multiple reference records, so the claim was not attributed to either entity.")
    cited_sources = []
    for item in claim_results:
        for source in item["sources"]:
            if source not in cited_sources:
                cited_sources.append(source)

    if status == "unverified":
        indicators.append("Unverified means no matching supported reference was found; it does not mean the claim is false.")
    if status == "inconsistent":
        indicators.append("At least one specific claim conflicts with a directly relevant trusted reference.")

    return module_result(
        "identity", status, indicators, risk=risk,
        limitations=LIMITATIONS + data_limitations,
        sources=cited_sources,
        matches=matches,
=======
from datetime import datetime, timezone
import re
from common import module_result

REGULATORY_INSTITUTIONS = [
    {
        "name": "Securities and Exchange Board of India (SEBI)",
        "aliases": ["sebi", "securities and exchange board of india"],
        "url": "https://www.sebi.gov.in/",
    },
    {
        "name": "Reserve Bank of India (RBI)",
        "aliases": ["rbi", "reserve bank of india"],
        "url": "https://www.rbi.org.in/",
    },
    {
        "name": "National Stock Exchange of India (NSE)",
        "aliases": ["nse", "nseindia"],
        "url": "https://www.nseindia.com/",
    },
    {
        "name": "BSE India",
        "aliases": ["bse", "bseindia"],
        "url": "https://www.bseindia.com/",
    },
]

# Professional designations (must be separated from person names)
DESIGNATION_RE = re.compile(
    r"\b((?:Chief|Senior|Lead|Head|Principal|Managing|Executive)\s+(?:[A-Z][A-Za-z]{1,}\s+){0,2}"
    r"(?:Strategist|Analyst|Officer|Director|Partner|Advisor|Adviser|Trader|Manager|Architect|Consultant)|"
    r"CEO|CFO|CTO|COO|Founder|Co-Founder|Managing Director)\b"
)
DESIGNATION_WORDS = {
    "chief",
    "senior",
    "lead",
    "head",
    "principal",
    "managing",
    "executive",
    "strategist",
    "analyst",
    "officer",
    "director",
    "partner",
    "advisor",
    "adviser",
    "trader",
    "manager",
    "architect",
    "consultant",
    "founder",
    "ceo",
    "cfo",
    "cto",
    "coo",
}

ENTITY_CANDIDATE_RE = re.compile(
    r"\b([A-Z][A-Za-z]{1,}(?:[ \t]+[A-Z][A-Za-z]{1,}){1,3})\b"
)

ORG_KEYWORDS = {
    "fintech",
    "capital",
    "technologies",
    "technology",
    "tech",
    "solutions",
    "ventures",
    "advisors",
    "advisory",
    "securities",
    "broking",
    "investments",
    "investment",
    "holdings",
    "group",
    "corp",
    "corporation",
    "ltd",
    "limited",
    "llp",
    "pvt",
    "inc",
    "bank",
    "fund",
    "funds",
    "labs",
    "finance",
    "financial",
    "global",
    "enterprise",
    "enterprises",
}

MARKETING_WORDS = {
    "trading",
    "secret",
    "secrets",
    "revealed",
    "experience",
    "needed",
    "signal",
    "signals",
    "guaranteed",
    "guarantee",
    "success",
    "return",
    "returns",
    "profit",
    "profits",
    "daily",
    "risk",
    "zero",
    "free",
    "limited",
    "availability",
    "spots",
    "slots",
    "seats",
    "offer",
    "join",
    "wealth",
    "accelerator",
    "special",
    "register",
    "click",
    "visit",
    "instant",
    "crypto",
    "forex",
    "stock",
    "stocks",
    "market",
    "markets",
    "income",
    "bonus",
    "strategy",
    "system",
    "method",
    "course",
    "webinar",
    "exclusive",
    "official",
    "approved",
    "verified",
    "assured",
    "whatsapp",
    "telegram",
    "vip",
    "today",
    "only",
    "now",
    "hurry",
    "last",
    "chance",
    "money",
    "double",
    "fast",
    "easy",
    "smart",
    "bot",
    "sebi",
    "rbi",
    "nse",
    "bse",
    "reg",
    "fake",
    "test",
    "no",
    "with",
    "and",
    "for",
    "the",
    "your",
}

# Relationship cue patterns mapped to explicit relationship types
RELATIONSHIP_PATTERNS = [
    (
        "regulatory_approval",
        re.compile(
            r"\b((?:SEBI|RBI|NSE|BSE|government)\s+(?:approved|verified|guaranteed|endorsed|certified|backed)"
            r"|(?:endorsed|approved|certified|backed)\s+by\s+(?:SEBI|RBI|NSE|BSE))\b",
            re.I,
        ),
    ),
    (
        "brand_endorsement",
        re.compile(
            r"\b((?i:endorsed|recommended|backed|promoted|featured)\s+(?i:by)[ \t]+[A-Z][A-Za-z]+(?:[ \t]+[A-Z][A-Za-z]+){1,2})\b"
        ),
    ),
    (
        "partnership",
        re.compile(
            r"\b((?i:in association with|partnered with|official partner of)[ \t]+[A-Z][A-Za-z]+(?:[ \t]+[A-Z][A-Za-z]+){0,3})\b"
        ),
    ),
    (
        "investment_recommendation",
        re.compile(
            r"\b([A-Z][A-Za-z]+(?:[ \t]+[A-Z][A-Za-z]+){1,2}[ \t]+(?i:recommends|advises|tips|picks))\b"
        ),
    ),
    (
        "company_investment",
        re.compile(
            r"\b([A-Z][A-Za-z]+(?:[ \t]+[A-Z][A-Za-z]+){1,2}[ \t]+(?i:invested in|backs|funded)[ \t]+[A-Z][A-Za-z]+(?:[ \t]+[A-Z][A-Za-z]+){0,3})\b"
        ),
    ),
]

LIMITATIONS = [
    "Trusted reference database contains only core official institutions; individual people and private firms are not verified automatically.",
    "Unverified means supporting evidence was not found; it is not proof of fraud.",
]


def _classify_candidate(phrase: str) -> str:
    """Classify a capitalized phrase as 'org', 'person', or 'ignore'."""
    words = phrase.split()
    lower_words = [w.lower() for w in words]

    # Exclude designations from person/org classification
    if any(w in DESIGNATION_WORDS for w in lower_words):
        return "ignore"

    if any(w in ORG_KEYWORDS for w in lower_words):
        non_org_marketing = sum(1 for w in lower_words if w in MARKETING_WORDS)
        if non_org_marketing >= 1 and not any(
            w in {"fintech", "capital", "technologies", "ventures", "securities", "broking", "holdings", "corp", "ltd", "llp", "pvt", "inc", "labs"}
            for w in lower_words
        ):
            return "ignore"
        return "org"

    if any(w in MARKETING_WORDS for w in lower_words):
        return "ignore"

    if 2 <= len(words) <= 3 and all(w.isalpha() and len(w) >= 2 for w in words):
        return "person"

    return "ignore"


def analyze_identity(text: str = "") -> dict:
    """Extract people, designations, organisations, institutions, and verified/unverified relationships."""
    text = (text or "").strip()
    if not text:
        return module_result(
            "identity",
            "not_run",
            ["No text provided."],
            limitations=LIMITATIONS,
            identified_people=[],
            identified_designations=[],
            identified_organisations=[],
            institutions_mentioned=[],
            claimed_associations=[],
            claimed_relationships=[],
        )

    date_checked = datetime.now(timezone.utc).date().isoformat()
    lowered = text.lower()

    institutions_mentioned: list[str] = []
    sources: list[dict] = []
    for ref in REGULATORY_INSTITUTIONS:
        if any(re.search(rf"\b{re.escape(alias)}\b", lowered) for alias in ref["aliases"]):
            institutions_mentioned.append(ref["name"])
            sources.append({"name": ref["name"], "url": ref["url"]})

    # 1. Extract designations separately
    identified_designations: list[str] = []
    for m in DESIGNATION_RE.finditer(text):
        desig = " ".join(m.group(0).split())
        if desig not in identified_designations:
            identified_designations.append(desig)

    # 2. Extract people and private organisations
    identified_people: list[str] = []
    identified_organisations: list[str] = []
    for m in ENTITY_CANDIDATE_RE.finditer(text):
        candidate = " ".join(m.group(1).split())
        kind = _classify_candidate(candidate)
        if kind == "org":
            if candidate not in identified_organisations:
                identified_organisations.append(candidate)
        elif kind == "person":
            if candidate not in identified_people:
                identified_people.append(candidate)

    # 3. Extract explicit relationships and deduplicate by (relationship_type, entity, organisation, claim_norm)
    claimed_relationships: list[dict] = []
    seen_rel_keys: set[tuple[str, str, str, str]] = set()
    primary_org = identified_organisations[0] if identified_organisations else None

    def add_relationship(
        *,
        entity: str,
        person: str | None,
        organisation: str | None,
        relationship_type: str,
        claim: str,
        status: str,
        supporting_source: dict | None,
        explanation: str,
    ) -> None:
        key = (
            relationship_type,
            (entity or "").lower(),
            (organisation or "").lower(),
            " ".join(claim.split()).lower(),
        )
        if key in seen_rel_keys:
            return
        seen_rel_keys.add(key)
        claimed_relationships.append(
            {
                "entity": entity,
                "person": person,
                "organisation": organisation,
                "relationship_type": relationship_type,
                "claim": claim,
                "status": status,
                "supporting_source": supporting_source,
                "date_checked": date_checked,
                "explanation": explanation,
            }
        )

    for rel_type, rx in RELATIONSHIP_PATTERNS:
        for m in rx.finditer(text):
            claim_text = " ".join(m.group(1).split())
            if rel_type == "regulatory_approval":
                inst_name = institutions_mentioned[0] if institutions_mentioned else "Regulatory Institution"
                add_relationship(
                    entity=inst_name,
                    person=None,
                    organisation=primary_org or inst_name,
                    relationship_type=rel_type,
                    claim=claim_text,
                    status="unverified",
                    supporting_source=sources[0] if sources else None,
                    explanation=(
                        "Regulatory approval or endorsement is claimed, but no official registry "
                        "confirmation is available."
                    ),
                )
            else:
                person_match = next((p for p in identified_people if p in claim_text), None)
                org_match = next((o for o in identified_organisations if o in claim_text), primary_org)
                entity_label = person_match or org_match or claim_text
                add_relationship(
                    entity=entity_label,
                    person=person_match,
                    organisation=org_match,
                    relationship_type=rel_type,
                    claim=claim_text,
                    status="unverified",
                    supporting_source=None,
                    explanation=(
                        f"Claimed {rel_type.replace('_', ' ')} could not be verified against trusted references."
                    ),
                )

    # 4. Detect employment / professional affiliation when a person appears with a designation and/or organisation
    if identified_people and (identified_designations or primary_org):
        for person in identified_people:
            # Skip if an explicit non-regulatory relationship for this person already exists
            has_explicit = any(r.get("person") == person for r in claimed_relationships)
            if has_explicit and not identified_designations:
                continue
            desig = identified_designations[0] if identified_designations else None
            if desig and primary_org:
                claim_str = f"{person} — {desig}, {primary_org}"
            elif desig:
                claim_str = f"{person} — {desig}"
            else:
                claim_str = f"{person} affiliated with {primary_org}"

            add_relationship(
                entity=person,
                person=person,
                organisation=primary_org,
                relationship_type="employment_affiliation",
                claim=claim_str,
                status="unverified",
                supporting_source=None,
                explanation=(
                    "Claimed professional affiliation between the named individual and organisation "
                    "is not confirmed in trusted references."
                ),
            )
    elif identified_people and not claimed_relationships:
        # Unknown person with no designation/organisation and no explicit endorsement cue
        for person in identified_people:
            add_relationship(
                entity=person,
                person=person,
                organisation=None,
                relationship_type="employment_affiliation",
                claim=f"Named individual: {person}",
                status="unverified",
                supporting_source=None,
                explanation="Individual is named in the material, with no verified supporting reference.",
            )

    if (
        not identified_people
        and not identified_organisations
        and not institutions_mentioned
        and not claimed_relationships
    ):
        return module_result(
            "identity",
            "no_indicators",
            ["No explicit person, organisation, or endorsement claims were detected in the available text."],
            risk=10,
            limitations=LIMITATIONS,
            identified_people=[],
            identified_designations=[],
            identified_organisations=[],
            institutions_mentioned=[],
            claimed_associations=[],
            claimed_relationships=[],
        )

    indicators: list[str] = []
    if identified_people:
        indicators.append(f"Person(s): {', '.join(identified_people)}")
    if identified_designations:
        indicators.append(f"Designation(s): {', '.join(identified_designations)}")
    if identified_organisations:
        indicators.append(f"Organisation(s): {', '.join(identified_organisations)}")
    if institutions_mentioned:
        has_reg_claim = any(r["relationship_type"] == "regulatory_approval" for r in claimed_relationships)
        if has_reg_claim:
            indicators.append(
                f"Regulatory institution(s) mentioned ({', '.join(institutions_mentioned)}) with unverified approval claim."
            )
        else:
            indicators.append(
                f"Regulatory institution(s) mentioned ({', '.join(institutions_mentioned)}) — mention alone does not imply endorsement or approval."
            )
    for rel in claimed_relationships:
        indicators.append(
            f"[{rel['relationship_type']}] {rel['claim']} — {rel['status']} (checked {rel['date_checked']})."
        )

    # Risk: higher if explicit endorsement/regulatory claim, moderate if unverified person/affiliation, lower if only neutral SEBI mention
    if any(r["relationship_type"] in ("brand_endorsement", "regulatory_approval") for r in claimed_relationships):
        risk = 65
    elif claimed_relationships or identified_people:
        risk = 55
    else:
        risk = 25

    return module_result(
        "identity",
        "unverified",
        indicators,
        risk=risk,
        sources=sources,
        limitations=LIMITATIONS,
        identified_people=identified_people,
        identified_designations=identified_designations,
        identified_organisations=identified_organisations,
        institutions_mentioned=institutions_mentioned,
        claimed_associations=[r["claim"] for r in claimed_relationships],
        claimed_relationships=claimed_relationships,
>>>>>>> bc4ac29 (Updated UI, frontend and added OCR)
    )
