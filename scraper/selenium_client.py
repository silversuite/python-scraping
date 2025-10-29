from __future__ import annotations

import time
from contextlib import contextmanager
from typing import Iterator

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


def build_chrome(headless: bool = True) -> webdriver.Chrome:
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-features=IsolateOrigins,site-per-process")
    options.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36"
    )
    options.add_argument("--window-size=1400,1000")
    options.set_capability("pageLoadStrategy", "eager")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.set_page_load_timeout(120)
    return driver


@contextmanager
def chrome_session(headless: bool = True) -> Iterator[webdriver.Chrome]:
    driver = build_chrome(headless=headless)
    try:
        yield driver
    finally:
        try:
            driver.quit()
        except Exception:
            pass


def fetch_html(url: str, wait_seconds: float = 3.0, retries: int = 2) -> str:
    last_exc = None
    for _ in range(retries + 1):
        try:
            with chrome_session(headless=True) as driver:
                driver.get(url)
                time.sleep(wait_seconds)
                return driver.page_source
        except Exception as exc:
            last_exc = exc
            time.sleep(2.0)
            continue
    raise last_exc if last_exc else RuntimeError("Failed to fetch html")


