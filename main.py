import sys
from utils import get_html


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

    page = get_html(base_url)
    print(page)



if __name__ == "__main__":
    main()
