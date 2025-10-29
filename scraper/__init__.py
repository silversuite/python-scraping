from __future__ import annotations

from bs4 import BeautifulSoup


def soup_parse(html: str):
    try:
        return BeautifulSoup(html, "lxml")
    except Exception:
        return BeautifulSoup(html, "html.parser")

