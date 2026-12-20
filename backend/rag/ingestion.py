
import json
import time
import logging
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import requests
import trafilatura


# Configuration
BASE_URL = "https://www.esetu.in"
SITEMAP_URL = f"{BASE_URL}/sitemap.xml"
ROBOTS_URL = f"{BASE_URL}/robots.txt"

USER_AGENT = "GoleTutorBot/1.0"

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "data"
OUTPUT_FILE = OUTPUT_DIR / "raw_documents.jsonl"

# Only collect pages relevant to Gole.
ALLOWED_PREFIXES = (
    "/gole-number-system",
    "/gole-knowledge-base",
    "/experience-in-gole",
    "/blogs/",
)

ALLOWED_EXACT = {
    "/",
    "/applied-ai/gole-ai-chatbot",
    "/applied-ai/solutions-and-tech-deep-dive",
}

DELAY_SECONDS = 1.5

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)

session = requests.Session()
session.headers.update({
    "User-Agent": USER_AGENT
})


def load_robots_parser():
    """Read robots.txt and prepare URL permission checks."""

    parser = RobotFileParser()
    parser.set_url(ROBOTS_URL)
    parser.read()

    logging.info("robots.txt loaded successfully")

    return parser


def get_sitemap_urls():
    """Extract URLs from the XML sitemap."""

    response = session.get(SITEMAP_URL, timeout=20)
    response.raise_for_status()

    root = ET.fromstring(response.content)

    namespace = {
        "sm": "http://www.sitemaps.org/schemas/sitemap/0.9"
    }

    urls = [
        element.text.strip()
        for element in root.findall(".//sm:loc", namespace)
        if element.text
    ]

    logging.info("Discovered %d sitemap URLs", len(urls))

    return urls


def is_relevant_url(url):
    """Keep only relevant public Gole pages."""

    parsed = urlparse(url)

    if parsed.scheme != "https":
        return False

    if parsed.netloc not in ("www.esetu.in", "esetu.in"):
        return False

    path = parsed.path.rstrip("/") or "/"

    if path in ALLOWED_EXACT:
        return True

    return any(
        path.startswith(prefix)
        for prefix in ALLOWED_PREFIXES
    )


def extract_page(url, robots):
    """Download and extract readable webpage content."""

    if not robots.can_fetch(USER_AGENT, url):
        logging.warning("Blocked by robots.txt: %s", url)
        return None

    try:
        response = session.get(url, timeout=25)
        response.raise_for_status()

        content_type = response.headers.get(
            "Content-Type", ""
        )

        if "text/html" not in content_type.lower():
            logging.warning("Not HTML: %s", url)
            return None

        downloaded = response.text

        text = trafilatura.extract(
            downloaded,
            include_comments=False,
            include_tables=True,
            favor_precision=True
        )

        if not text or len(text.strip()) < 50:
            logging.warning("No useful text extracted: %s", url)
            return None

        return {
            "url": url,
            "title": urlparse(url).path,
            "content": text.strip()
        }

    except requests.RequestException as error:
        logging.error("Failed to fetch %s: %s", url, error)
        return None


def run_crawler():
    """Discover, filter, crawl and save Gole documents."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    robots = load_robots_parser()

    sitemap_urls = get_sitemap_urls()

    relevant_urls = [
        url for url in sitemap_urls
        if is_relevant_url(url)
    ]

    logging.info(
        "Relevant URLs selected: %d",
        len(relevant_urls)
    )

    documents = []

    for index, url in enumerate(relevant_urls, start=1):

        logging.info(
            "Processing %d/%d: %s",
            index,
            len(relevant_urls),
            url
        )

        document = extract_page(url, robots)

        if document:
            documents.append(document)

        time.sleep(DELAY_SECONDS)

    with OUTPUT_FILE.open(
        "w",
        encoding="utf-8"
    ) as file:

        for document in documents:
            file.write(
                json.dumps(document, ensure_ascii=False)
                + "\n"
            )

    logging.info(
        "Successfully extracted %d documents",
        len(documents)
    )

    logging.info("Saved documents to: %s", OUTPUT_FILE)


if __name__ == "__main__":
    run_crawler()
