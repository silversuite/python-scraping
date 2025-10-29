import csv
import sys
from pathlib import Path

from scraper.shopify import scrape_simple_product, scrape_shopify_product, detect_shopify_case
from scraper.offwhite import scrape_offwhite_product, detect_offwhite_case


OUTPUT_DIR = Path("data")
OUTPUT_DIR.mkdir(exist_ok=True)


DETECTION_CSV = OUTPUT_DIR / "case_detection.csv"
PRODUCTS_CSV = OUTPUT_DIR / "products.csv"


CSV_FIELDS = [
    "Type",
    "SKU",
    "Name",
    "Description",
    "Stock",
    "Sale price",
    "Regular price",
    "Categories",
    "Tags",
    "Images",
    "Parent",
    "Attribute 1",
    "Value 1",
    "Attribute 2",
    "Value 2",
    "is_upload",
    "Brand"
]


def write_detection(rows):
    with DETECTION_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["url", "case"])  # case=Case 1 or Case 2
        writer.writerows(rows)


def write_products(rows):
    with PRODUCTS_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)

def main():
    urls = [
        "https://www.youngla.com/products/712-long-socks",
        "https://www.youngla.com/products/w5193?variant=44945944215740",
        "https://www.off---white.com/en-us/women/shoes/sneakers/out-of-office-calf-leather-sneakes-OWIA259C99LEA0060140.html",
    ]

    detection_rows = []
    product_rows = []

    case = detect_shopify_case(urls[0])
    detection_rows.append([urls[0], case])
    product_rows.extend(scrape_simple_product(urls[0]))
    
    case = detect_shopify_case(urls[1])
    detection_rows.append([urls[1], case])
    product_rows.extend(scrape_shopify_product(urls[1]))
    
    case = detect_offwhite_case(urls[2])
    detection_rows.append([urls[2], case])
    product_rows.extend(scrape_offwhite_product(urls[2]))

    # scrape_offwhite_product
    # Normalize to CSV schema
    # write_detection(detection_rows)
    write_products(product_rows)

if __name__ == "__main__":
    sys.exit(main())


