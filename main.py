import sys
import asyncio
from async_crawler import AsyncCrawler
from json_report import write_json_report


async def main_async():
    base_url = ""
    max_concurrency = 1

    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)
    elif len(sys.argv) > 4:
        print("too many arguments provided")
        sys.exit(1)
    else:
        base_url = sys.argv[1]
        try:
            if len(sys.argv) >= 3:
                max_concurrency = int(sys.argv[2])
            else:
                max_concurrency = 1
        except ValueError:
            print(f"Invalid max_concurrency value: {sys.argv[2]}")
            max_concurrency = 1


        try:
            if len(sys.argv) == 4:
                max_pages = int(sys.argv[3])
            else:
                max_pages = None
        except ValueError:
            print(f"Invalid max_pages value: {sys.argv[3]}")
            max_pages = None

        print("starting crawl of:", base_url)

    async with AsyncCrawler(base_url, base_url, max_concurrency, max_pages) as crawler:
        page_data = await crawler.crawl()
        print("++++++++++++++++++++++++++")
        print(f"Number of pages found: {len(page_data.keys())}")
        write_json_report(page_data)
if __name__ == "__main__":
    asyncio.run(main_async())
