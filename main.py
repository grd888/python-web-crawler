import sys
from crawl import crawl_page


def main():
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

    page = crawl_page(base_url)
    print("++++++++++++++++++++++++++")
    print(f"Number of pages found: {len(page.keys())}")

if __name__ == "__main__":
    main()
