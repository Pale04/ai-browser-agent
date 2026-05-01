from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from .state import WebScrapingState


def _build_driver() -> webdriver.Chrome:
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
    return webdriver.Chrome(options=options)


def extract_content_from_web_page(state: WebScrapingState) -> dict:
    driver = _build_driver()
    try:
        driver.get(state.urls[-1])
        page = driver.page_source
    finally:
        driver.quit()

    state.extracted_content.append(page)
    state.visited_urls.append(state.urls[-1])

    return {
        "extracted_content": state.extracted_content,
        "depth_level": state.depth_level + 1,
        "visited_urls": state.visited_urls,
    }
