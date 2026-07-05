from urllib.parse import urlparse


def normalize_url(url):
    (scheme, netloc, path, params, query, fragment ) = urlparse(url)
    normalized = f"{netloc}{path}"
    # remove trailing slash/slashes
    while normalized.endswith("/"):
        normalized = normalized[:-1]

    return normalized
