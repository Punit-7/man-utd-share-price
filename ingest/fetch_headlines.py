"""Download Guardian articles tagged Manchester United."""

import os
import time
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.environ["GUARDIAN_API_KEY"]
URL = "https://content.guardianapis.com/search"
OUT = Path("data/raw/headlines.csv")


def fetch_page(page, from_date):
    params = {
        "tag": "football/manchester-united",
        "from-date": from_date,
        "order-by": "oldest",
        "page-size": 200,
        "page": page,
        "show-fields": "trailText",
        "show-tags": "tone",
        "api-key": API_KEY,
    }
    response = requests.get(URL, params=params, timeout=30)
    response.raise_for_status()
    return response.json()["response"]


def to_rows(results):
    rows = []
    for item in results:
        tones = [tag["id"] for tag in item.get("tags", [])]
        rows.append(
            {
                "article_id": item["id"],
                "published_at": item["webPublicationDate"],
                "headline": item["webTitle"],
                "trail_text": item.get("fields", {}).get("trailText"),
                "is_match_report": "tone/matchreports" in tones,
                "url": item["webUrl"],
            }
        )
    return rows


def main(from_date="2012-08-01"):
    first = fetch_page(1, from_date)
    total_pages = first["pages"]
    print(f"{first['total']} articles on {total_pages} pages")
    rows = to_rows(first["results"])
    for page in range(2, total_pages + 1):
        time.sleep(1)  # stay well under the rate limit
        rows += to_rows(fetch_page(page, from_date)["results"])
        print(f"page {page}/{total_pages}")
    headlines = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    headlines.to_csv(OUT, index=False)
    print(f"Saved {len(headlines)} rows to {OUT}")


if __name__ == "__main__":
    main()
