from urllib.parse import urlparse
from bs4 import BeautifulSoup, Tag


def normalize_url(url):
    (scheme, netloc, path, params, query, fragment ) = urlparse(url)
    normalized = f"{netloc}{path}"
    # remove trailing slash/slashes
    while normalized.endswith("/"):
        normalized = normalized[:-1]

    return normalized


def get_heading_from_html(html: str) -> str:
    soup = BeautifulSoup(html, 'html.parser')
    h1 = soup.find("h1")
    h_tag = h1 if h1 else soup.find("h2")
    return h_tag.get_text(strip=True) if isinstance(h_tag, Tag) else ""

def get_first_paragraph_from_html(html: str) -> str:
    soup = BeautifulSoup(html, 'html.parser')
    p_tags = soup.find_all("p")
    for p_tag in p_tags:
        if p_tag.parent.name == "main":
            return p_tag.get_text(strip=True)
    return p_tags[0].get_text(strip=True)