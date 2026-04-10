import hashlib
import re
from typing import Any

# ---------------------------------------------------------------------------
# Category keyword map — order matters for tie-breaking: more specific first.
# Each list contains lowercase substrings to search in title + content.
# ---------------------------------------------------------------------------
_CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "VPN & Network": [
        "vpn", "network", "wifi", "wi-fi", "ethernet", "proxy",
        "dns", "ip address", "firewall", "bandwidth", "connectivity",
        "remote access", "tunnel", "subnet",
    ],
    "Authentication & MFA": [
        "mfa", "2fa", "two-factor", "multi-factor", "authentication",
        "login", "password", "sso", "single sign-on", "okta", "ldap",
        "active directory", "credential", "passphrase",
    ],
    "Software & Licensing": [
        "software", "license", "install", "application", "subscription",
        "microsoft", "office", "adobe", "saas", "tool", "version",
        "upgrade", "download", "activation",
    ],
    "Hardware": [
        "hardware", "laptop", "computer", "printer", "monitor",
        "keyboard", "mouse", "device", "equipment", "workstation",
        "docking", "peripheral", "battery", "charger",
    ],
    "Security & Compliance": [
        "security", "compliance", "gdpr", "hipaa", "sox", "encryption",
        "data protection", "audit", "vulnerability", "patch", "incident",
        "breach", "malware", "ransomware", "endpoint",
    ],
    "Tickets & SLA": [
        "ticket", "sla", "support", "helpdesk", "service desk",
        "jira", "servicenow", "escalation", "priority", "response time",
        "resolution", "request", "queue",
    ],
    "Remote Work": [
        "remote", "work from home", "wfh", "home office", "virtual",
        "telecommute", "zoom", "teams", "collaboration", "distributed",
        "offsite", "off-site",
    ],
    "Email & Phishing": [
        "email", "phishing", "spam", "outlook", "gmail", "attachment",
        "suspicious", "mailbox", "distribution list", "spoofing",
        "impersonation", "link",
    ],
}

# ---------------------------------------------------------------------------
# Intent keyword map — evaluated in order; first match wins.
# "Informational" is the explicit fallback with no keywords.
# ---------------------------------------------------------------------------
_INTENT_KEYWORDS: dict[str, list[str]] = {
    "Troubleshooting": [
        "error", "issue", "problem", "fix", "resolve", "not working",
        "failed", "troubleshoot", "debug", "crash", "unable", "cannot",
        "broken", "symptom",
    ],
    "Policy": [
        "policy", "rule", "requirement", "must", "shall", "prohibited",
        "mandatory", "compliance", "guideline", "standard", "regulation",
        "enforced", "violation",
    ],
    "Access Request": [
        "access", "permission", "request", "approve", "grant", "role",
        "privilege", "authorization", "request form", "onboarding",
        "provisioning",
    ],
    "Security": [
        "security", "threat", "vulnerability", "attack", "malware",
        "breach", "encrypt", "protect", "incident", "risk", "phishing",
        "ransomware",
    ],
    "Process": [
        "step", "procedure", "workflow", "process", "follow", "guide",
        "how to", "instructions", "walkthrough", "checklist", "stage",
    ],
    "Informational": [],  # explicit fallback — no keywords needed
}

# Common English stop words filtered during keyword extraction
_STOP_WORDS: frozenset[str] = frozenset({
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "being", "have", "has", "had", "do", "does", "did", "will", "would",
    "could", "should", "may", "might", "can", "this", "that", "these",
    "those", "it", "its", "as", "if", "then", "than", "so", "not", "no",
    "nor", "both", "either", "each", "more", "most", "also", "into",
    "through", "during", "before", "after", "above", "below", "between",
    "out", "off", "over", "under", "again", "once", "here", "there",
    "when", "where", "why", "how", "all", "any", "some", "such", "up",
    "about", "what", "which", "who", "they", "them", "their", "we",
    "our", "you", "your", "he", "she", "his", "her", "use", "used",
    "using", "make", "made", "need", "needs", "get", "see", "set",
})


def extract_sections(document: str) -> list[dict[str, str]]:
    """
    Split a markdown document on '## ' headings.
    Returns a list of {title, content} dicts.
    Sections with empty content after cleaning are skipped.
    """
    # re.MULTILINE makes ^ match start of each line
    parts = re.split(r"^## ", document, flags=re.MULTILINE)

    sections: list[dict[str, str]] = []
    for part in parts[1:]:  # parts[0] is preamble before first heading — skip
        lines = part.strip().splitlines()
        if not lines:
            continue
        title = lines[0].strip()
        content = "\n".join(lines[1:]).strip()
        if title and content:
            sections.append({"title": title, "content": content})

    return sections


def clean_text(text: str) -> str:
    """
    Normalize whitespace in a text block:
    - Strip leading/trailing whitespace
    - Collapse multiple spaces to one
    - Collapse multiple blank lines to one
    - Remove markdown inline code backticks but keep content
    """
    # Remove inline code markers (keep the text inside)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    # Collapse runs of spaces/tabs to a single space
    text = re.sub(r"[ \t]+", " ", text)
    # Collapse 3+ newlines to 2
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def classify_category(section: dict[str, str]) -> str:
    """
    Assign the best-matching category using keyword frequency scoring.
    Scores title matches 2x higher than body matches to weight headings.
    Falls back to 'Security & Compliance' if no keywords match at all.
    """
    title_text = section["title"].lower()
    body_text = section["content"].lower()

    scores: dict[str, int] = {}
    for category, keywords in _CATEGORY_KEYWORDS.items():
        score = 0
        for kw in keywords:
            if kw in title_text:
                score += 2  # title match is a stronger signal
            if kw in body_text:
                score += 1
        scores[category] = score

    best_category = max(scores, key=lambda k: scores[k])
    # If nothing matched, return a safe default rather than a random winner
    return best_category if scores[best_category] > 0 else "Security & Compliance"


def classify_intent(section: dict[str, str]) -> str:
    """
    Assign intent type using ordered keyword matching.
    Evaluated top-to-bottom; first match wins to avoid ambiguity.
    """
    text = (section["title"] + " " + section["content"]).lower()

    for intent, keywords in _INTENT_KEYWORDS.items():
        if intent == "Informational":
            continue  # skip fallback during matching
        if any(kw in text for kw in keywords):
            return intent

    return "Informational"


def extract_keywords(text: str) -> list[str]:
    """
    Extract 3–6 representative keywords by word frequency.
    - Tokenises to lowercase alpha words of 3+ chars
    - Filters stop words
    - Returns top words by frequency, clamped to [3, 6]
    """
    tokens = re.findall(r"\b[a-z]{3,}\b", text.lower())
    filtered = [t for t in tokens if t not in _STOP_WORDS]

    freq: dict[str, int] = {}
    for word in filtered:
        freq[word] = freq.get(word, 0) + 1

    # Sort by frequency descending, then alphabetically for determinism
    ranked = sorted(freq.keys(), key=lambda w: (-freq[w], w))

    # Always return between 3 and 6 keywords
    top = ranked[:6]
    return top if len(top) >= 3 else ranked  # return whatever exists if < 3


def generate_hash(text: str) -> str:
    """
    SHA-256 of the lowercased, stripped content.
    Used for deduplication — same content always produces the same hash.
    """
    normalized = text.lower().strip()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()
