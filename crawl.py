from __future__ import annotations

from urllib.parse import urlparse, urljoin
from typing import TypedDict
from bs4 import BeautifulSoup, Tag
from utils import get_html

def _make_soup(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, 'html.parser')

def normalize_url(url):
    (scheme, netloc, path, params, query, fragment ) = urlparse(url)
    normalized = f"{netloc}{path}"
    # remove trailing slash/slashes
    while normalized.endswith("/"):
        normalized = normalized[:-1]

    return normalized


def get_heading_from_html(html: str) -> str:
    soup = _make_soup(html)
    h1 = soup.find("h1")
    h_tag = h1 if h1 else soup.find("h2")
    return h_tag.get_text(strip=True) if isinstance(h_tag, Tag) else ""

def get_first_paragraph_from_html(html: str) -> str:
    soup = _make_soup(html)
    p_tags = soup.find_all("p")
    for p_tag in p_tags:
        if p_tag.parent.name == "main":
            return p_tag.get_text(strip=True)
    if not p_tags:
        return ""
    return p_tags[0].get_text(strip=True)


def get_urls_from_html(html, base_url) -> list[str]:
    soup = _make_soup(html)
    a_tags = soup.find_all("a")
    urls = []
    for a_tag in a_tags:
        url = a_tag.get("href")
        if url.startswith('http'):
            urls.append(url)
        else:
            urls.append(urljoin(base_url,url))
    return urls


def get_images_from_html(html, base_url):
    soup = _make_soup(html)
    img_tags = soup.find_all("img")
    img_urls = []
    for img_tag in img_tags:
        img_url = img_tag.get("src")
        if img_url is None:
            continue
        if img_url.startswith("http"):
            img_urls.append(img_url)
        else:
            img_urls.append(urljoin(base_url, img_url))
    return img_urls


def extract_page_data(html: str, page_url: str):
    return PageData(
        url=page_url,
        heading=get_heading_from_html(html),
        first_paragraph=get_first_paragraph_from_html(html),
        outgoing_links=get_urls_from_html(html, page_url),
        image_urls=get_images_from_html(html, page_url)
    )





class PageData(TypedDict):
    url: str
    heading: str
    first_paragraph: str
    outgoing_links: list[str]
    image_urls: list[str]
