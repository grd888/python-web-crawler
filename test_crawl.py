import unittest
from crawl import normalize_url, get_heading_from_html, get_first_paragraph_from_html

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

    def test_get_heading_from_html_basic(self):
        cases = [
            ("<html><body><h1>Test Title</h1></body></html>", "Test Title"),
            ("<html><body><h2>Secondary Title</h2></body></html>", "Secondary Title"),
            ("<html><body><p>No heading here</p></body></html>", ""),
            ("<html><body><h1>  Title With Spaces  </h1></body></html>", "Title With Spaces"),
        ]
        for (input_body, expected) in cases:
            with self.subTest(input_body=input_body):
                actual = get_heading_from_html(input_body)
                self.assertEqual(actual, expected)



    def test_get_first_paragraph_from_html_main_priority(self):
        cases = [
            (
                '''<html><body>
                    <p>Outside paragraph.</p>
                    <main>
                        <p>Main paragraph.</p>
                    </main>
                </body></html>
                ''',
                "Main paragraph.",
            ),
            (
                '''<html><body>
                    <main>
                        <p>First main paragraph.</p>
                        <p>Second main paragraph.</p>
                    </main>
                    <p>Outside paragraph.</p>
                </body></html>
                ''',
                "First main paragraph.",
            ),
            (
                '''<html><body>
                    <p>First outside paragraph.</p>
                    <p>Second outside paragraph.</p>
                </body></html>
                ''',
                "First outside paragraph.",
            ),
        ]

        for input_body, expected in cases:
            with self.subTest(input_body=input_body):
                actual = get_first_paragraph_from_html(input_body)
                self.assertEqual(actual, expected)

if __name__ == "__main__":
    unittest.main()
