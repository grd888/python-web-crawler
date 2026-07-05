import unittest
from crawl import normalize_url

class TestCrawl(unittest.TestCase):
    def test_normalize_url(self):
        cases = [
            ("https://www.boot.dev", "www.boot.dev"),
            ("https://www.boot.dev/", "www.boot.dev"),
            ("https://www.boot.dev/blog/path", "www.boot.dev/blog/path"),
            ("https://www.boot.dev/blog/path/", "www.boot.dev/blog/path"),
            ("https://www.boot.dev/blog/path//", "www.boot.dev/blog/path"),
            ("https://boot.dev/blog/path", "boot.dev/blog/path"),
            ("https://www.boot.dev/blog/path?x=1", "www.boot.dev/blog/path"),
            ("https://www.boot.dev/blog/path#section", "www.boot.dev/blog/path"),
        ]

        for input_url, expected in cases:
            with self.subTest(input_url=input_url):
                actual = normalize_url(input_url)
                self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()