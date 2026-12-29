"""Download each notice in urls.txt once and save a copy in pages/."""
import time
from pathlib import Path

import requests

# robots.txt allows addresses under this path, but not the list page itself.
ALLOWED = "https://dec.ny.gov/news/environmental-notice-bulletin/"
PAGES = Path("pages")
WAIT_SECONDS = 5


def file_name(url):
    """Turn a notice address into a unique file name."""
    return url.removeprefix(ALLOWED).strip("/").replace("/", "__") + ".html"


def main():
    PAGES.mkdir(exist_ok=True)
    urls = Path("urls.txt").read_text().split()

    for url in urls:
        if not url.startswith(ALLOWED) or url == ALLOWED:
            print("Skipped, not a notice page:", url)
            continue

        path = PAGES / file_name(url)
        if path.exists():
            print("Already saved:", path.name)
            continue

        response = requests.get(url, timeout=30)
        if response.status_code == 404:
            print("Not found, check the link:", url)
        elif response.status_code != 200:
            print("Stopping. The site answered", response.status_code, "for", url)
            break
        else:
            path.write_text(response.text, encoding="utf-8")
            print("Saved:", path.name)

        time.sleep(WAIT_SECONDS)


if __name__ == "__main__":
    main()
