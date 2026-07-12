import unittest

from async_crawler import AsyncCrawler


class FakeAsyncCrawler(AsyncCrawler):
    def __init__(self, pages):
        super().__init__("https://crawler-test.com", "https://crawler-test.com", verbose=False)
        self.pages = pages
        self.requests = []

    async def get_html(self, url):
        self.requests.append(url)
        return self.pages[url]


class TestAsyncCrawlPage(unittest.IsolatedAsyncioTestCase):
    async def test_crawl_page_does_not_fetch_duplicate_urls(self):
        crawler = FakeAsyncCrawler(
            {
                "https://crawler-test.com": """
                    <html><body>
                        <p>Home</p>
                        <a href="/about">About</a>
                        <a href="https://crawler-test.com/about">About again</a>
                    </body></html>
                """,
                "https://crawler-test.com/about": """
                    <html><body>
                        <p>About</p>
                    </body></html>
                """,
            }
        )

        page_data = await crawler.crawl_page(
            "https://crawler-test.com",
            "https://crawler-test.com",
        )

        self.assertEqual(len(page_data), 2)
        self.assertEqual(
            crawler.requests,
            [
                "https://crawler-test.com",
                "https://crawler-test.com/about",
            ],
        )

    async def test_crawl_page_hard_stops_at_max_pages(self):
        crawler = FakeAsyncCrawler(
            {
                "https://crawler-test.com": """
                    <html><body>
                        <p>Home</p>
                        <a href="/about">About</a>
                        <a href="/contact">Contact</a>
                    </body></html>
                """,
                "https://crawler-test.com/about": """
                    <html><body>
                        <p>About</p>
                    </body></html>
                """,
                "https://crawler-test.com/contact": """
                    <html><body>
                        <p>Contact</p>
                    </body></html>
                """,
            }
        )
        crawler.max_pages = 2

        page_data = await crawler.crawl_page(
            "https://crawler-test.com",
            "https://crawler-test.com",
        )

        self.assertEqual(len(page_data), 2)
        self.assertTrue(crawler.should_stop)


if __name__ == "__main__":
    unittest.main()
