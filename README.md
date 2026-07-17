# Python Web Crawler

An asynchronous command-line crawler that maps the pages on a website and writes
the results to a JSON report. It follows links on the starting URL's domain,
avoids visiting the same normalized URL twice, and limits concurrent requests so
the crawl can be tuned for the target site.

For every HTML page it visits, the crawler records:

- The page URL
- The first `<h1>` heading, falling back to `<h2>`
- The first paragraph inside `<main>`, falling back to the page's first paragraph
- All outgoing links
- All image URLs

## Requirements

- Python 3.13 or newer
- [uv](https://docs.astral.sh/uv/) (recommended), or another Python package
  manager

## Installation

Clone the repository and install its dependencies:

```bash
git clone https://github.com/grd888/python-web-crawler.git
cd python-web-crawler
uv sync
```

To use `pip` instead:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

## Usage

```bash
uv run python main.py <url> [max_concurrency] [max_pages]
```

Arguments:

| Argument | Description | Default |
| --- | --- | --- |
| `url` | Absolute URL where the crawl begins | Required |
| `max_concurrency` | Maximum number of simultaneous HTTP requests | `1` |
| `max_pages` | Maximum number of pages to visit | No limit |

For example, crawl up to 50 pages while making at most 5 requests at once:

```bash
uv run python main.py https://example.com 5 50
```

The crawler prints its progress and creates `report.json` in the current working
directory. The report contains a URL-sorted array such as:

```json
[
  {
    "url": "https://example.com",
    "heading": "Example Domain",
    "first_paragraph": "This domain is for use in illustrative examples.",
    "outgoing_links": [
      "https://www.iana.org/domains/example"
    ],
    "image_urls": []
  }
]
```

External links and images are included in the page data, but only pages with the
same host as the starting URL are fetched. Responses with an error status or a
non-HTML content type are skipped.

> [!NOTE]
> Use a conservative concurrency setting and make sure you have permission to
> crawl the target site. This project does not currently interpret `robots.txt`
> or apply a per-request delay.

## Running the tests

The test suite covers URL normalization, HTML extraction, duplicate-page
handling, and page limits:

```bash
uv run python -m unittest
```

## Benchmarking concurrency

Use the included benchmark to compare several concurrency levels against a site:

```bash
uv run python benchmark_async.py https://example.com
```

By default it tests concurrency values of 1, 2, 5, and 10. Supply your own values
after the URL if needed:

```bash
uv run python benchmark_async.py https://example.com 1 4 8
```

## Project structure

| File | Purpose |
| --- | --- |
| `main.py` | Parses CLI arguments, runs the crawler, and writes the report |
| `async_crawler.py` | Coordinates asynchronous, same-domain crawling |
| `crawl.py` | Normalizes URLs and extracts data from HTML |
| `json_report.py` | Sorts and serializes crawl results |
| `benchmark_async.py` | Measures crawl duration at different concurrency levels |
| `test_crawl.py` | Tests parsing and extraction helpers |
| `test_crawl_page.py` | Tests recursive crawling behavior |
