from __future__ import annotations

import asyncio
import sys
import time

from async_crawler import AsyncCrawler


DEFAULT_CONCURRENCY_VALUES = [1, 2, 5, 10]


async def time_crawl(base_url: str, max_concurrency: int) -> tuple[float, int]:
    start = time.perf_counter()
    async with AsyncCrawler(
        base_url,
        base_url,
        max_concurrency=max_concurrency,
        verbose=False,
    ) as crawler:
        page_data = await crawler.crawl_page(base_url, base_url)
    elapsed = time.perf_counter() - start
    return elapsed, len(page_data)


async def main_async() -> None:
    if len(sys.argv) < 2:
        print("usage: python benchmark_async.py <url> [max_concurrency ...]")
        sys.exit(1)

    base_url = sys.argv[1]
    concurrency_values = DEFAULT_CONCURRENCY_VALUES
    if len(sys.argv) > 2:
        concurrency_values = [int(value) for value in sys.argv[2:]]

    print(f"Benchmarking {base_url}")
    print("concurrency | pages | seconds")
    print("------------+-------+--------")

    for max_concurrency in concurrency_values:
        elapsed, page_count = await time_crawl(base_url, max_concurrency)
        print(f"{max_concurrency:>11} | {page_count:>5} | {elapsed:>7.2f}")


if __name__ == "__main__":
    asyncio.run(main_async())
