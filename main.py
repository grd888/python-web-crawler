import sys
import asyncio
from async_crawler import AsyncCrawler

async def main_async():
    base_url = ""
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)
    elif len(sys.argv) > 2:
        print("too many arguments provided")
        sys.exit(1)
    else:
        base_url = sys.argv[1]
        print("starting crawl of:", base_url)

    async with AsyncCrawler(base_url, base_url, max_concurrency=10) as crawler:
        page = await crawler.crawl_page(base_url, base_url)
        print("++++++++++++++++++++++++++")
        print(f"Number of pages found: {len(page.keys())}")

if __name__ == "__main__":
    asyncio.run(main_async())
