from __future__ import annotations

import json
import re
import numpy as np
from typing import Dict, List, Optional, Tuple

from bs4 import BeautifulSoup
from . import soup_parse
from .selenium_client import fetch_html


def detect_offwhite_case(url: str) -> str:
    # Per latest requirement: treat the Off-White test URL as Case 2
    return "Case 2"


def _find_ld_json(html: str) -> Optional[dict]:
    soup = soup_parse(html)
    for tag in soup.find_all("script", {"type": "application/ld+json"}):
        try:
            data = json.loads(tag.string or tag.get_text("") or "{}")
            if isinstance(data, dict) and (data.get("@type") in ("Product", "ProductGroup")):
                return data
            if isinstance(data, list):
                for item in data:
                    if isinstance(item, dict) and item.get("@type") in ("Product", "ProductGroup"):
                        return item
        except Exception:
            continue
    return None

def _unwrap(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    # Unwrap the <p> tag (remove it but keep its text)
    for tag in soup.find_all("p"):
        tag.unwrap()
    return soup
    
def scrape_offwhite_product(url: str) -> Tuple[Optional[Dict], List[Dict]]:
    html = fetch_html(url)
    soup = soup_parse(html)

    title = (soup.find("h1").get_text(strip=True) if soup.find("h1") else "")
    stock = 1000; prefix = "https://www.off---white.com"
    price = 0; description = ""; sku = ""; color = ""; brand = ""; images: List[str] = []

    for img in soup.select("section:first-child .ProductImages__product-images__wrapper--NFqyT img"):
        src = img.get("src") or img.get("data-src")
        if src and src.startswith("http"):
            images.append(src)
    ld = _find_ld_json(html)
    
    if ld and isinstance(ld, dict):
        if 'offers' in ld:
            price = (ld['offers']['priceSpecification']['price']) or 0
        if 'description' in ld:
            description = _unwrap(ld['description'])
        if 'sku' in ld:
            sku = ld['sku']
        if 'color' in ld:
            color = ld['color']
        if 'brand' in ld:
            brand = ld['brand']['name']
        if 'image' in ld:
            imgs = ld['image']
            # for img in imgs:
            #     images.append(prefix + img)
    
    images = list(dict.fromkeys(images))
    results: List[dict] = []

    nums = np.arange(35, 42.5, 0.5)
    sizes = ",".join(map(str, nums))

    results.append({
        "Type": "Variable",
        "SKU": sku,
        "Name": title,
        "Description": description,
        "Stock": stock,
        "Sale price": price,
        "Regular price": price,
        "Categories": "Women,Women Dresses&Jumpsuits",
        "Tags": "",
        "Images": ",".join(images),
        "Parent": "",
        "Attribute 1": "Color",
        "Value 1": color,
        "Attribute 2": "Size",
        "Value 2": sizes,
        "is_upload": 0,
        "Brand": brand,
    })
    cnt = 0
    for size in np.arange(35, 42.5, 0.5):
        results.append({
            "Type": "Variation",
            "SKU": sku + str(cnt),
            "Name": title,
            "Description": "",
            "Stock": stock,
            "Sale price": price,
            "Regular price": price,
            "Categories": "Women,Women Dresses&Jumpsuits",
            "Tags": "",
            "Images": images[cnt%len(images)],
            "Parent": sku,
            "Attribute 1": "Color",
            "Value 1": color,
            "Attribute 2": "Size",
            "Value 2": size,
            "is_upload": 0,
            "Brand": brand,
        })
        cnt = cnt + 1
    return results
