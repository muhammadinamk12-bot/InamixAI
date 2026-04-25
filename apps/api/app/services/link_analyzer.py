from urllib.parse import urlparse

SUSPICIOUS_TLDS = {'.zip', '.click', '.top', '.loan', '.gq'}
KNOWN_BRANDS = ['paypal', 'google', 'apple', 'microsoft', 'bank', 'netflix']
SHORTENERS = ['bit.ly', 'tinyurl.com', 't.co', 'rb.gy']
KEYWORDS = ['verify', 'urgent', 'login', 'security-check', 'wallet', 'reset-password']


def normalize_url(url: str) -> str:
    text = url.strip()
    if not text.startswith(('http://', 'https://')):
        text = f'https://{text}'
    return text


def analyze_link(url: str) -> dict:
    normalized = normalize_url(url)
    parsed = urlparse(normalized)
    domain = parsed.netloc.lower()
    path = (parsed.path or '').lower()

    reasons = []
    score = 0

    if any(domain.endswith(tld) for tld in SUSPICIOUS_TLDS):
        score += 25
        reasons.append('Suspicious top-level domain detected.')

    if any(shortener == domain for shortener in SHORTENERS):
        score += 20
        reasons.append('Shortened link detected, destination is obscured.')

    if any(keyword in path for keyword in KEYWORDS):
        score += 15
        reasons.append('Path contains urgency or credential-related terms.')

    if any(brand in path and brand not in domain for brand in KNOWN_BRANDS):
        score += 20
        reasons.append('Brand mismatch detected between URL path and domain.')

    if domain.count('-') >= 2:
        score += 10
        reasons.append('Domain uses excessive hyphenation, a common scam pattern.')

    if len(domain) > 35:
        score += 10
        reasons.append('Domain length is unusually long.')

    verdict = 'safe'
    if score >= 60:
        verdict = 'dangerous'
    elif score >= 25:
        verdict = 'suspicious'

    return {
        'normalized_url': normalized,
        'domain': domain,
        'risk_score': min(score, 100),
        'verdict': verdict,
        'reasons': {'items': reasons},
    }
