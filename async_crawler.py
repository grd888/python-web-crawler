from __future__ import annotations
import asyncio
import aiohttp
from urllib.parse import urlparse
from crawl import PageData, normalize_url, extract_page_data


class AsyncCrawler():
    def __init__(self, base_url, base_domain, max_concurrency=5, max_pages=None, verbose=True):
        self.base_url: str = base_url
        self.base_domain: str = base_domain
        self.page_data: dict[str, PageData] = {}
        self.lock = asyncio.Lock()
        self.max_concurrency = max_concurrency
        self.max_pages = max_pages
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.session = None
        self.verbose = verbose
        self.should_stop = False
        self.all_tasks = set()
        self.accepted_tasks = set()

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self


    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()


    async def add_page_visit(self, normalized_url, current_url):
        if self.should_stop:
            return False
        async with self.lock:
            if self.max_pages is not None and len(self.page_data) >= self.max_pages:
                self.should_stop = True
                print("Reached maximum number of pages to crawl.")
                current_task = asyncio.current_task()
                for task in self.all_tasks:
                    if task is not current_task and task not in self.accepted_tasks:
                        task.cancel()
                return False
            if normalized_url in self.page_data:
                return False
            self.page_data[normalized_url] = PageData(
                url=current_url,
                heading="",
                first_paragraph="",
                outgoing_links=[],
                image_urls=[],
            )
            current_task = asyncio.current_task()
            if current_task in self.all_tasks:
                self.accepted_tasks.add(current_task)
                current_task.add_done_callback(self.accepted_tasks.discard)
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
        return page_data

    async def crawl_page(
            self,
            base_url: str,
            current_url: str,
            page_data: dict[str, PageData] | None = None,
        ) -> dict[str, PageData]:
            if self.should_stop:
                return self.page_data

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
                self.all_tasks.add(task)
                task.add_done_callback(self.all_tasks.discard)

            await asyncio.gather(*tasks, return_exceptions=True)

            return self.page_data
