from urllib.parse import urljoin

import requests
import trafilatura
from bs4 import BeautifulSoup

from .state import WebScrapingState


def extract_pure_main_content(html: str) -> str | None:
    return trafilatura.extract(html, include_links=True, include_comments=False)


def identify_links_from_html(state: WebScrapingState) -> dict:
    html = state.extracted_content[-1]
    soup = BeautifulSoup(html, "html.parser")

    state.useful_links.clear()
    for link in soup.find_all("a", href=True):
        href_attribute = link["href"]
        base_url = state.urls[-1]
        full_url = urljoin(base_url, href_attribute)

        if state.urls[-1] != full_url and state.visited_urls.count(full_url) == 0:
            if full_url.startswith("http") and "#" not in href_attribute:
                description = link.get_text(strip=True) or "No description"
                state.useful_links.append(f"{full_url} = {description}")

    unique_links = set(state.useful_links)
    return {"useful_links": list(unique_links)}


def is_url_reachable(url: str) -> bool:
    try:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }
        response = requests.head(url, headers=headers, allow_redirects=True, timeout=10)

        if response.status_code == 405:
            response = requests.get(url, headers=headers, stream=True, timeout=10)

        return response.status_code == 200
    except requests.exceptions.RequestException as e:
        print(e)
        return False
