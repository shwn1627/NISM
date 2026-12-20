import re
import difflib
from urllib.parse import urlparse
from common import module_result

# Temporary list. In Step 4 this moves into a trusted-references file.
OFFICIAL_DOMAINS = ["sebi.gov.in", "nseindia.com", "bseindia.com", "rbi.org.in"]

SUSPICIOUS_TLDS = {"xyz", "top", "click", "icu", "vip", "shop", "site", "live", "cfd", "buzz", "sbs", "online"}
SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "cutt.ly", "rb.gy", "is.gd", "goo.gl"}
MESSAGING = {"wa.me", "t.me", "chat.whatsapp.com", "api.whatsapp.com"}
KEYWORDS = re.compile(r"invest|profit|trad(e|ing)|signal|vip|wealth|crypto|forex|stock", re.I)
REG_FORMAT = re.compile(r"^IN[A-Z]\d{9}$", re.I)        # e.g. INH000000001
SEBI_LOOKUP = "https://www.sebi.gov.in/intermediaries.html"   # confirm this link yourself

LIMITATIONS = [
    "No live registry lookup is done: registration must be checked on official SEBI resources.",
    "URL checks are offline heuristics (no domain age or reputation data).",
    "'Not verified' does not mean fraudulent.",
]
STRONG_URL_FLAGS = (
    "Address is a raw IP",
    "Domain uses punycode",
    "URL contains user-info",
    "URL contains a malformed port",
    "Link is a URL shortener",
    "Link leads to a private messaging",
    "Domain resembles the official",
)


def check_url(url):
    """Returns (list of red flags, risk points 0-100, host, is_official)."""
    full = url if "//" in url else "http://" + url
    try:
        parsed = urlparse(full)
    except ValueError:
        return ["URL could not be parsed; its destination was not checked."], 15, "", False
    if "://" in url and parsed.scheme not in ("http", "https"):
        return ["URL uses an unsupported scheme; its destination was not checked."], 15, "", False
    host = (parsed.hostname or "").lower()
    if not host:
        return ["URL has no valid host; its destination was not checked."], 15, "", False

    # official domain or a subdomain of one (e.g. www.sebi.gov.in)
    for d in OFFICIAL_DOMAINS:
        if host == d or host.endswith("." + d):
            return [f"{host} belongs to a known official domain."], 0, host, True

    flags, risk = [], 0

    def add(points, message):
        nonlocal risk
        risk += points
        flags.append(message)

    if parsed.scheme != "https":
        add(10, "Connection is not HTTPS; this alone does not establish that the site is unsafe.")
    if parsed.username is not None or parsed.password is not None:
        add(35, "URL contains user-info before the host, which can disguise the actual destination.")
    try:
        port = parsed.port
    except ValueError:
        port = None
        add(15, "URL contains a malformed port number.")
    if port is not None and port not in (80, 443):
        add(10, "URL uses a non-standard web port.")
    if len(host.split(".")) > 5:
        add(10, "URL has an unusually deep subdomain structure.")
    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host):
        add(30, "Address is a raw IP, not a domain name.")
    if "xn--" in host:
        add(25, "Domain uses punycode (possible look-alike characters).")
    if host.count("-") >= 3:
        add(15, "Domain contains many hyphens.")
    tld = host.split(".")[-1]
    if tld in SUSPICIOUS_TLDS:
        add(15, f"Domain ends in .{tld}, often used by throwaway sites.")
    if host in SHORTENERS:
        add(20, "Link is a URL shortener that hides its real destination.")
    if host in MESSAGING:
        add(20, "Link leads to a private messaging group or chat.")
    if KEYWORDS.search(host):
        add(10, "Domain name contains investment or trading keywords.")

    # look-alike check: does it resemble an official domain without being it?
    label = host.split(".")[-2] if "." in host else host
    for d in OFFICIAL_DOMAINS:
        name = d.split(".")[0]                     # "sebi", "nseindia", ...
        similar = difflib.SequenceMatcher(None, label, name).ratio() >= 0.8
        if similar or (len(name) >= 3 and name in host):
            add(40, f"Domain resembles the official '{d}' but is not that domain.")
            break

    return flags, min(risk, 100), host, False


def analyze_platform(url="", registration_no=""):
    url = (url or "").strip()
    registration_no = (registration_no or "").strip()

    if not url and not registration_no:
        return module_result("platform", "not_run",
                             ["No URL or registration number was provided."],
                             limitations=LIMITATIONS,
                             registration_check={
                                 "stage_a_format": {"status": "not_run", "value": None},
                                 "stage_b_official_lookup": {"status": "not_run"},
                                 "stage_c_entity_match": {"status": "not_run"},
                             })

    indicators, risk = [], 30          # 30 = "not verified" baseline
    registration_check = {
        "stage_a_format": {"status": "not_provided", "value": None},
        "stage_b_official_lookup": {
            "status": "not_run",
            "reason": "No live SEBI registry lookup is implemented.",
        },
        "stage_c_entity_match": {
            "status": "not_run",
            "reason": "No registry result or registered-entity name is available for comparison.",
        },
    }
    steps = [
        f"Look up the adviser yourself on SEBI's official site: {SEBI_LOOKUP}",
        "Type the official website into your browser instead of using the ad's link.",
    ]

    if url:
        flags, url_risk, _, official = check_url(url)
        indicators += flags
        if official:
            risk = 5
        elif url_risk:
            strong_signal = any(flag.startswith(STRONG_URL_FLAGS) for flag in flags)
            other_signals = [
                flag for flag in flags
                if not flag.startswith("Connection is not HTTPS")
            ]
            if strong_signal or len(other_signals) >= 2:
                risk = max(risk, 35 + url_risk)
            else:
                risk = max(risk, min(49, 30 + url_risk))
        else:
            indicators.append("No URL red flags found (this is not a guarantee of safety).")

    if registration_no:
        if REG_FORMAT.match(registration_no):
            indicators.append(f"{registration_no.upper()} has a valid SEBI-style format. "
                              "It has NOT been confirmed against the registry.")
            registration_check["stage_a_format"] = {
                "status": "valid_format",
                "value": registration_no.upper(),
                "category": "not supplied; category-specific validation was not performed",
            }
        else:
            risk += 15
            indicators.append(f"'{registration_no}' does not match the usual SEBI "
                              "registration format (e.g. INH000000000).")
            registration_check["stage_a_format"] = {
                "status": "invalid_format",
                "value": registration_no,
                "category": "not supplied; category-specific validation was not performed",
            }

    risk = min(risk, 100)
    status = "suspicious_indicators" if risk >= 55 else "not_verified"
    return module_result("platform", status, indicators, risk=risk,
                         limitations=LIMITATIONS, verification_steps=steps,
                         sources=[{"name": "SEBI intermediaries", "url": SEBI_LOOKUP}],
                         registration_check=registration_check)