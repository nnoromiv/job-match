from __future__ import annotations

import importlib
import re
import sys
from collections.abc import Callable, Iterable, Mapping
from contextlib import AbstractContextManager
from typing import Protocol, cast

# Tags whose content we always strip (noise)
STRIP_TAGS = {"script", "style", "nav", "header", "footer", "aside", "noscript", "iframe"}

SelectorValue = str | re.Pattern[str]
Selector = Mapping[str, SelectorValue]

# Candidate container selectors - ordered by specificity
JOB_SELECTORS: tuple[Selector, ...] = (
    # Semantic / ARIA
    {"role": "main"},
    # Common job board class patterns
    {"class": re.compile(r"job[-_]?(description|details|content|posting|body)", re.I)},
    {"class": re.compile(r"(description|details|posting|content)[-_]?job", re.I)},
    {"id": re.compile(r"job[-_]?(description|details|content|posting|body)", re.I)},
    # LinkedIn
    {"class": re.compile(r"job-view-layout|jobs-description", re.I)},
    # Greenhouse
    {"id": "content"},
    {"class": re.compile(r"job-post", re.I)},
    # Lever
    {"class": re.compile(r"content-wrapper|posting-content", re.I)},
    # Workday
    {"data-automation-id": re.compile(r"job-posting-details", re.I)},
    # Generic article/main/section fallback
)

FALLBACK_TAGS = ("article", "main", "section")


class HttpxResponse(Protocol):
    text: str

    def raise_for_status(self) -> None:
        ...


class HttpxClient(Protocol):
    def get(self, url: str) -> HttpxResponse:
        ...


class HttpxClientFactory(Protocol):
    def __call__(
        self,
        *,
        headers: Mapping[str, str],
        timeout: float,
        follow_redirects: bool,
    ) -> AbstractContextManager[HttpxClient]:
        ...


class HttpxModule(Protocol):
    Client: HttpxClientFactory


class HtmlElement(Protocol):
    name: str | None

    def decompose(self) -> None:
        ...

    def find_all(self) -> Iterable[HtmlElement]:
        ...

    def find(self, name: str | None = None, attrs: Mapping[str, object] | None = None) -> HtmlElement | None:
        ...

    def get_text(self, separator: str = "\n") -> str:
        ...


class Bs4Module(Protocol):
    BeautifulSoup: Callable[[str, str], HtmlElement]


def load_httpx() -> HttpxModule:
    try:
        return cast(HttpxModule, importlib.import_module("httpx"))
    except ImportError as exc:
        raise ImportError("httpx library is required to fetch job descriptions. Please install it with 'pip install httpx'.") from exc


def load_bs4() -> Bs4Module:
    try:
        return cast(Bs4Module, importlib.import_module("bs4"))
    except ImportError as exc:
        raise ImportError("BeautifulSoup library is required to parse job descriptions. Please install it with 'pip install beautifulsoup4'.") from exc


def fetch_html(url: str) -> str:
    httpx = load_httpx()
    
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-GB,en;q=0.9",
    }

    with httpx.Client(headers=headers, timeout=20.0, follow_redirects=True) as client:
        response = client.get(url)
        response.raise_for_status()
        return response.text
    

def parse_job_description(html: str) -> str:
    bs4 = load_bs4()
    soup = bs4.BeautifulSoup(html, "html.parser")

    for tag in soup.find_all():
        if tag.name in STRIP_TAGS:
            tag.decompose()

    container: HtmlElement | None = None
    for selector in JOB_SELECTORS:
        container = soup.find(attrs=selector)
        if container:
            break

    if not container:
        for tag_name in FALLBACK_TAGS:
            container = soup.find(tag_name)
            if container:
                break

    if not container:
        container = soup.find("body") or soup

    # Extract and clean text
    raw_text = container.get_text(separator="\n")
    lines = [line.strip() for line in raw_text.splitlines()]

    cleaned: list[str] = []
    prev_blank = False
    for line in lines:
        if not line:
            if not prev_blank:
                cleaned.append("")
            prev_blank = True
        else:
            cleaned.append(line)
            prev_blank = False

    return "\n".join(cleaned).strip()


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python fetch_job.py \"https://example.com/job\"", file=sys.stderr)
        sys.exit(1)

    url = sys.argv[1]

    if not url.startswith("http://") and not url.startswith("https://"):
        print(f"ERROR: Invalid URL (must start with http:// or https://): {url}", file=sys.stderr)
        sys.exit(1)

    try:
        print(f"Fetching: {url}", file=sys.stderr)
        html = fetch_html(url)
        text = parse_job_description(html)

        if not text.strip():
            print("WARNING: Could not extract meaningful text from this URL.", file=sys.stderr)
            print("The page may require JavaScript to render.", file=sys.stderr)
            print("Try copying and pasting the job description text directly.", file=sys.stderr)
            sys.exit(1)

        word_count = len(text.split())
        print("=== JOB DESCRIPTION FETCHED ===")
        print(f"URL: {url}")
        print(f"Words extracted: {word_count}")
        print("================================\n")
        print(text)

    except RuntimeError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        # httpx HTTP errors, connection errors, etc.
        print(f"ERROR fetching URL: {e}", file=sys.stderr)
        print("If the page requires login or JavaScript, paste the job text directly.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
