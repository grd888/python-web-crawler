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


def crawl_page(
    base_url: str,
    current_url: str | None = None,
    page_data: dict[str, PageData] | None = None,
) -> dict[str, PageData]:
    if current_url is None:
        current_url = base_url
    if page_data is None:
        page_data = {}

    parsed_base = urlparse(base_url)
    parsed_current = urlparse(current_url)
    if parsed_base.netloc != parsed_current.netloc:
        return page_data
    normalized_current = normalize_url(current_url)
    if normalized_current in page_data:
        return page_data

    try:
        html = get_html(current_url)
        print(f"Got html from {current_url}")
    except ValueError:
        return page_data

    page_data[normalized_current] = extract_page_data(html, current_url)

    for next_url in page_data[normalized_current]["outgoing_links"]:
        crawl_page(base_url, next_url, page_data)

    return page_data


class PageData(TypedDict):
    url: str
    heading: str
    first_paragraph: str
    outgoing_links: list[str]
    image_urls: list[str]
