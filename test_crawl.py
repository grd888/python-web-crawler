import unittest
from crawl import (
    PageData,
    normalize_url,
    get_heading_from_html,
    get_first_paragraph_from_html,
    get_urls_from_html,
    get_images_from_html,
    extract_page_data
)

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


    def test_get_urls_from_html(self):
        cases = [
            ("https://crawler-test.com",
             '<html><body><a href="https://crawler-test.com"><span>Boot.dev</span></a></body></html>',
             ["https://crawler-test.com"]),
            ("https://crawler-test.com",
             '<html><body><a href="https://crawler-test.com/a"><span>Boot.dev</span></a></body></html>',
             ["https://crawler-test.com/a"]),
            ("https://crawler-test.com",
             '<html><body><a href="/a"><span>Boot.dev</span></a></body></html>',
             ["https://crawler-test.com/a"]),
            ("https://crawler-test.com",
             '<html><body><a href="/a">A</a><a href="/b">B</a><a href="https://example.com/c">C</a></body></html>',
             ["https://crawler-test.com/a", "https://crawler-test.com/b", "https://example.com/c"]),
            ("https://crawler-test.com/blog/",
             '<html><body><a href="post-1">Post 1</a><a href="../about">About</a></body></html>',
             ["https://crawler-test.com/blog/post-1", "https://crawler-test.com/about"]),
            ("https://crawler-test.com",
             '<html><body><a href="/search?q=python#results">Search</a></body></html>',
             ["https://crawler-test.com/search?q=python#results"]),
            ("https://crawler-test.com",
             '<html><body><a href="//cdn.crawler-test.com/assets/app.css">CSS</a></body></html>',
             ["https://cdn.crawler-test.com/assets/app.css"]),
            ("https://crawler-test.com",
             "<html><body><p>No links here</p></body></html>",
             []),
        ]
        for (input_url, input_body, expected) in cases:
            with self.subTest(input_url=input_url, input_body=input_body):
                actual = get_urls_from_html(input_body, input_url)
                self.assertEqual(actual, expected)

    def test_get_images_from_html(self):
        cases = [
            ("https://crawler-test.com",
             '<html><body><img src="/logo.png" alt="Logo"></body></html>',
             ["https://crawler-test.com/logo.png"]),
            ("https://crawler-test.com",
             '<html><body><img src="https://images.crawler-test.com/hero.jpg" alt="Hero"></body></html>',
             ["https://images.crawler-test.com/hero.jpg"]),
            ("https://crawler-test.com",
             '<html><body><img src="assets/thumb.png" alt="Thumb"></body></html>',
             ["https://crawler-test.com/assets/thumb.png"]),
            ("https://crawler-test.com/blog/",
             '<html><body><img src="../static/banner.png" alt="Banner"></body></html>',
             ["https://crawler-test.com/static/banner.png"]),
            ("https://crawler-test.com",
             '<html><body><img src="//cdn.crawler-test.com/img/icon.svg" alt="Icon"></body></html>',
             ["https://cdn.crawler-test.com/img/icon.svg"]),
            ("https://crawler-test.com",
             '<html><body><img src="/a.png"><img src="/b.png"><img src="https://example.com/c.png"></body></html>',
             ["https://crawler-test.com/a.png", "https://crawler-test.com/b.png", "https://example.com/c.png"]),
            ("https://crawler-test.com",
             "<html><body><p>No images here</p></body></html>",
             []),
        ]
        for (input_url, input_body, expected) in cases:
            with self.subTest(input_url=input_url, input_body=input_body):
                actual = get_images_from_html(input_body, input_url)
                self.assertEqual(actual, expected)


    def test_extract_page_data_basic(self):
        cases = [
            (
                "https://crawler-test.com",
                '''<html><body>
                    <h1>Test Title</h1>
                    <p>This is the first paragraph.</p>
                    <a href="/link1">Link 1</a>
                    <img src="/image1.jpg" alt="Image 1">
                </body></html>
                ''',
                PageData(
                    url="https://crawler-test.com",
                    heading="Test Title",
                    first_paragraph="This is the first paragraph.",
                    outgoing_links=["https://crawler-test.com/link1"],
                    image_urls=["https://crawler-test.com/image1.jpg"]
                ),
            ),
            (
                "https://crawler-test.com/blog/",
                '''<html><body>
                    <h2>Fallback Heading</h2>
                    <p>Outside paragraph.</p>
                    <main>
                        <p>Main paragraph wins.</p>
                    </main>
                    <a href="post-1">Post 1</a>
                    <a href="../about">About</a>
                    <img src="../static/banner.png" alt="Banner">
                </body></html>
                ''',
                PageData(
                    url="https://crawler-test.com/blog/",
                    heading="Fallback Heading",
                    first_paragraph="Main paragraph wins.",
                    outgoing_links=[
                        "https://crawler-test.com/blog/post-1",
                        "https://crawler-test.com/about",
                    ],
                    image_urls=["https://crawler-test.com/static/banner.png"]
                ),
            ),
            (
                "https://crawler-test.com",
                '''<html><body>
                    <p>No heading here.</p>
                    <a href="https://example.com/a">External</a>
                    <a href="//cdn.crawler-test.com/assets/app.css">CDN</a>
                    <img src="https://images.crawler-test.com/hero.jpg" alt="Hero">
                    <img src="/thumb.png" alt="Thumb">
                </body></html>
                ''',
                PageData(
                    url="https://crawler-test.com",
                    heading="",
                    first_paragraph="No heading here.",
                    outgoing_links=[
                        "https://example.com/a",
                        "https://cdn.crawler-test.com/assets/app.css",
                    ],
                    image_urls=[
                        "https://images.crawler-test.com/hero.jpg",
                        "https://crawler-test.com/thumb.png",
                    ]
                ),
            ),
            (
                "https://crawler-test.com/empty",
                '''<html><body>
                    <h1>No Paragraphs</h1>
                    <a href="/">Home</a>
                </body></html>
                ''',
                PageData(
                    url="https://crawler-test.com/empty",
                    heading="No Paragraphs",
                    first_paragraph="",
                    outgoing_links=["https://crawler-test.com/"],
                    image_urls=[]
                ),
            ),
        ]

        for input_url, input_body, expected in cases:
            with self.subTest(input_url=input_url, heading=expected["heading"]):
                actual = extract_page_data(input_body, input_url)
                self.assertEqual(actual, expected)
if __name__ == "__main__":
    unittest.main()
