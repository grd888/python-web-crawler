from __future__ import annotations
import asyncio
import aiohttp
from urllib.parse import urlparse
from crawl import PageData, normalize_url, extract_page_data


class AsyncCrawler():
    def __init__(self, base_url, base_domain, max_concurrency=5, verbose=True):
        self.base_url: str = base_url
        self.base_domain: str = base_domain
        self.page_data: dict[str, PageData] = {}
        self.lock = asyncio.Lock()
        self.max_concurrency = max_concurrency
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.session = None
        self.verbose = verbose

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self


    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()


    async def add_page_visit(self, normalized_url, current_url):
        async with self.lock:
            if normalized_url in self.page_data:
                return False
            self.page_data[normalized_url] = PageData(
                url=current_url,
                heading="",
                first_paragraph="",
                outgoing_links=[],
                image_urls=[],
            )
            return True


    async def remove_page_visit(self, normalized_url):
        async with self.lock:
            del self.page_data[normalized_url]


    async def get_html(self, url):
        async with self.semaphore:
            async with self.session.get(
                    url,
                    headers={"User-Agent": "BootCrawler/1.0"}
            ) as response:
                if response.status >= 400:
                    raise ValueError(f"failed to get HTML from {url}: status code {response.status}")
                if not response.headers["content-type"].startswith("text/html"):
                    raise ValueError("response is not text/html")
                return await response.text()

    async def crawl(self):
        page_data = await self.crawl_page(self.base_url, self.base_domain, self.page_data)
        for page in page_data.values():
            print(page)

    async def crawl_page(
            self,
            base_url: str,
            current_url: str,
            page_data: dict[str, PageData] | None = None,
        ) -> dict[str, PageData]:


            parsed_base = urlparse(base_url)
            parsed_current = urlparse(current_url)
            if parsed_base.netloc != parsed_current.netloc:
                return self.page_data

            normalized_current = normalize_url(current_url)
            if not await self.add_page_visit(normalized_current, current_url):
                return self.page_data
            try:
                html = await self.get_html(current_url)
                if self.verbose:
                    print(f"Got html from {current_url}")
            except ValueError:
                await self.remove_page_visit(normalized_current)
                return self.page_data

            async with self.lock:
                self.page_data[normalized_current] = extract_page_data(html, current_url)
            tasks = []
            for next_url in self.page_data[normalized_current]["outgoing_links"]:
                task = asyncio.create_task(self.crawl_page(base_url, next_url,page_data))
                tasks.append(task)
            await asyncio.gather(*tasks)

            return self.page_data
