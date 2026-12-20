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
    )
