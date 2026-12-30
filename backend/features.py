import ipaddress
import re
from urllib.parse import urlparse

SUSPICIOUS_KEYWORDS = (
    "login",
    "signin",
    "verify",
    "secure",
    "update",
    "account",
    "bank",
    "wallet",
    "confirm",
    "reset",
    "urgent",
    "billing",
    "support",
    "free",
    "bonus",
)

SHORTENER_DOMAINS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "ow.ly",
    "is.gd",
    "buff.ly",
    "rebrand.ly",
}

FEATURE_NAMES = [
    "url_length",
    "hostname_length",
    "path_length",
    "dot_count",
    "hyphen_count",
    "at_count",
    "digit_count",
    "digit_ratio",
    "subdomain_count",
    "uses_https",
    "has_ip_address",
    "suspicious_keyword_count",
    "has_punycode",
    "double_slash_in_path",
    "query_param_count",
    "is_shortener",
]


def _normalize_url(url: str) -> str:
    cleaned = url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", cleaned):
        return f"http://{cleaned}"
    return cleaned


def _is_ip_address(hostname: str) -> bool:
    if not hostname:
        return False
    try:
        ipaddress.ip_address(hostname)
        return True
    except ValueError:
        return False


def extract_features(url: str) -> dict:
    normalized = _normalize_url(url)
    parsed = urlparse(normalized)
    hostname = (parsed.hostname or "").lower()
    path = parsed.path or ""
    query = parsed.query or ""
    lower_url = normalized.lower()

    digit_count = sum(ch.isdigit() for ch in normalized)
    url_len = len(normalized)
    keyword_hits = sum(1 for kw in SUSPICIOUS_KEYWORDS if kw in lower_url)

    return {
        "url_length": url_len,
        "hostname_length": len(hostname),
        "path_length": len(path),
        "dot_count": hostname.count("."),
        "hyphen_count": hostname.count("-"),
        "at_count": normalized.count("@"),
        "digit_count": digit_count,
        "digit_ratio": round(digit_count / max(url_len, 1), 4),
        "subdomain_count": max(hostname.count(".") - 1, 0),
        "uses_https": 1 if parsed.scheme.lower() == "https" else 0,
        "has_ip_address": 1 if _is_ip_address(hostname) else 0,
        "suspicious_keyword_count": keyword_hits,
        "has_punycode": 1 if "xn--" in hostname else 0,
        "double_slash_in_path": 1 if "//" in path else 0,
        "query_param_count": len([part for part in query.split("&") if part]),
        "is_shortener": 1 if hostname in SHORTENER_DOMAINS else 0,
    }


def features_to_vector(features: dict) -> list[float]:
    return [float(features[name]) for name in FEATURE_NAMES]


def get_risk_reasons(features: dict) -> list[str]:
    reasons = []
    if features["has_ip_address"]:
        reasons.append("Uses a raw IP address instead of a domain name")
    if features["uses_https"] == 0:
        reasons.append("Uses unencrypted HTTP instead of HTTPS")
    if features["at_count"] > 0:
        reasons.append("Contains '@' symbol that can obscure the real destination")
    if features["has_punycode"]:
        reasons.append("Contains punycode ('xn--') which may indicate lookalike characters")
    if features["suspicious_keyword_count"] >= 2:
        reasons.append("Contains multiple urgent or account-related keywords")
    elif features["suspicious_keyword_count"] == 1:
        reasons.append("Contains an account or security keyword in the URL")
    if features["hyphen_count"] >= 2:
        reasons.append("Hostname uses multiple hyphens")
    if features["subdomain_count"] >= 3:
        reasons.append("Deeply nested subdomain structure")
    if features["url_length"] >= 75:
        reasons.append("Unusually long URL")
    if features["is_shortener"]:
        reasons.append("Uses a URL shortening service")
    if features["double_slash_in_path"]:
        reasons.append("Contains '//' inside the URL path")
    return reasons