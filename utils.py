import requests

def get_html(url):
    response = requests.get(url, headers={"User-Agent": "BootCrawler/1.0"})
    if response.status_code >= 400:
        raise ValueError(f"failed to get HTML from {url}: status code {response.status_code}")
    if not response.headers["content-type"].startswith("text/html"):
        raise ValueError("response is not text/html")
    return response.text


