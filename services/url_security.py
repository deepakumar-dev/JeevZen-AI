"""
JeevZen AI - URL Security Analysis

Multimodal AI-Powered Scam Detection
and Digital Safety Assistant.

This module performs local, rule-based URL inspection.
It does not visit websites or verify live domain reputation.
"""
import ipaddress
import re
from urllib.parse import urlsplit


SHORTENER_DOMAINS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "is.gd",
    "cutt.ly",
    "shorturl.at",
    "ow.ly",
    "rb.gy",
    "rebrand.ly",
    "buff.ly",
}

SUSPICIOUS_KEYWORDS = {
    "login", "verify", "verification", "update", "secure",
    "account", "banking", "password", "wallet", "payment",
    "claim", "reward", "free", "urgent", "confirm", "signin",
    "credential", "otp",
}

SENSITIVE_SUBDOMAIN_WORDS = {
    "login", "secure", "verify", "account", "bank", "banking",
    "wallet", "signin",
}


def inspect_url(url: str) -> dict:
    """Inspect URL structure without visiting the website.

    This is a local, rule-based inspection. It does not check live
    domain reputation, resolve shortened links, or prove safety.
    """
    if not isinstance(url, str) or not url.strip():
        raise ValueError("Please enter a URL to analyse.")

    url = url.strip()

    if any(ord(char) < 32 for char in url):
        raise ValueError("The URL contains invalid control characters.")
    if any(char.isspace() for char in url):
        raise ValueError("The URL must not contain spaces.")
    if url.startswith("//"):
        raise ValueError("Please enter a complete website address.")

    # Accept an address with or without an explicit HTTP(S) scheme.
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        parsed = urlsplit(url)
        scheme = parsed.scheme.lower()
    else:
        parsed = urlsplit("//" + url)
        scheme = ""

    if scheme and scheme not in {"http", "https"}:
        raise ValueError("Only HTTP and HTTPS URLs are supported.")

    try:
        hostname = parsed.hostname
        port = parsed.port
    except ValueError as exc:
        raise ValueError("Invalid URL or port number.") from exc

    if not hostname:
        raise ValueError("Invalid URL. Please enter a valid website address.")

    hostname = hostname.lower().rstrip(".")
    if not hostname:
        raise ValueError("Invalid URL. Please enter a valid website address.")

    indicators = []
    details = []

    def add_indicator(message: str, severity: str = "medium") -> None:
        indicators.append({"message": message, "severity": severity})

    # 1. Scheme checks
    if not scheme:
        add_indicator("No explicit HTTP or HTTPS scheme was provided.", "low")
    elif scheme == "http":
        add_indicator(
            "The URL uses HTTP rather than HTTPS. The connection does not use HTTPS encryption.",
            "medium",
        )
    else:
        details.append("The URL uses HTTPS. HTTPS alone does not prove website safety.")

    # 2. Embedded credentials
    if parsed.username is not None or parsed.password is not None:
        add_indicator(
            "The URL contains embedded username or password information.",
            "high",
        )

    # 3. Direct IP address
    try:
        ip = ipaddress.ip_address(hostname)
        add_indicator(f"The hostname is a direct IP address: {ip}.", "high")
        if ip.is_private or ip.is_loopback or ip.is_link_local:
            add_indicator(
                "The URL points to a private, loopback or link-local IP address.",
                "medium",
            )
    except ValueError:
        pass

    # 4. Punycode / internationalised domain indicator
    if "xn--" in hostname:
        add_indicator(
            "The hostname contains punycode encoding. Check for possible lookalike characters.",
            "medium",
        )

    # 5. Hostname and subdomain structure
    host_labels = hostname.split(".")
    if len(host_labels) >= 5:
        add_indicator(
            "The hostname contains many subdomain levels. Check which domain actually owns the website.",
            "medium",
        )

    if len(host_labels) > 2:
        subdomains = host_labels[:-2]
        suspicious_subdomains = [
            label for label in subdomains if label in SENSITIVE_SUBDOMAIN_WORDS
        ]
        if suspicious_subdomains:
            add_indicator(
                "Sensitive-looking words appear in the subdomain: "
                + ", ".join(suspicious_subdomains)
                + ". Check the actual registered domain carefully.",
                "medium",
            )

    # 6. Recognised URL shorteners
    if hostname in SHORTENER_DOMAINS:
        add_indicator(
            "The URL uses a recognised link-shortening service. Its final destination is not visible in this URL.",
            "medium",
        )

    # 7. Suspicious keywords (weak indicators only)
    searchable_url = (hostname + " " + parsed.path + " " + parsed.query).lower()
    found_keywords = sorted({
        word for word in SUSPICIOUS_KEYWORDS
        if re.search(rf"(?<![a-z0-9]){re.escape(word)}(?![a-z0-9])", searchable_url)
    })
    if found_keywords:
        add_indicator(
            "Potentially sensitive or promotional keywords were found: "
            + ", ".join(found_keywords)
            + ". Keywords alone do not prove fraud.",
            "low",
        )

    # 8. Custom port
    if port is not None:
        add_indicator(f"The URL specifies a custom port: {port}.", "low")

    # 9. Unusually long URL
    if len(url) > 200:
        add_indicator("The URL is unusually long. Review its parameters carefully.", "low")

    # 10. Encoded path observation
    if re.search(r"%[0-9a-fA-F]{2}", parsed.path):
        details.append("The URL path contains percent-encoded characters.")

    # 11. Empty hostname labels / malformed dot structure
    if any(not label for label in host_labels):
        add_indicator("The hostname contains an unusual dot structure.", "high")

    if not indicators:
        details.append("No basic suspicious URL patterns were detected.")

    severity_counts = {
        level: sum(item["severity"] == level for item in indicators)
        for level in ("high", "medium", "low")
    }

    return {
        "original_url": url,
        "scheme": scheme or "Not explicitly provided",
        "hostname": hostname,
        "port": port,
        "indicators": indicators,
        "details": details,
        "severity_counts": severity_counts,
        "indicator_count": len(indicators),
        "checks_performed": [
            "URL scheme",
            "Embedded credentials",
            "IP address",
            "Punycode",
            "Subdomain structure",
            "Known URL shorteners",
            "Suspicious keywords",
            "Custom port",
            "URL length",
            "Encoded URL path",
            "Hostname structure",
        ],
        "limitations": [
            "The website was not opened.",
            "Live domain reputation was not checked.",
            "The final destination of shortened links was not resolved.",
            "No guarantee of website safety can be provided.",
        ],
    }
