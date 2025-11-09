from typing import List, Dict, Any
import os
import sys

import argparse  # for CLI args

import requests  # for http
from bs4 import BeautifulSoup  # for html parsing
from concurrent.futures import ThreadPoolExecutor, as_completed  # concurrency

WIKI_URL = "https://en.wikipedia.org/wiki/List_of_countries_and_dependencies_by_population"
FLAGS_DIR = "flags"
OUTPUT_HTML = "countries_by_population.html"

USER_AGENT = ("Mozilla/5.0 (Linux; Android 14) "
              "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0")


def fetch_html(url: str) -> str:
    """
    Fetch HTML content from a URL.
    Uses a custom User-Agent to mimic a browser and avoid blocking.

    Args:
        url: Wikipedia page URL.

    Returns:
        Raw HTML content (str).
    """
    r = requests.get(url, headers={'User-Agent': USER_AGENT}, timeout=3)
    r.raise_for_status()
    return r.text


def parse_population_table(html: str) -> List[Dict[str, Any]]:
    """
    Parse population table and extract:
      country, population, date, flag URL.

    Args:
        html: Wikipedia page HTML from WIKI_URL.

    Returns:
        List of dicts with keys:
        'country', 'population', 'date', 'flag_url'.
    """
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table", {"class": "wikitable"})
    rows = table.find("tbody").find_all("tr")[2:]  # skip first two rows
    records = []

    for row in rows:
        cols = row.find_all("td")
        country = cols[0].get_text(strip=True)
        population = int(cols[1].get_text(strip=True).replace(",", ""))
        date = cols[3].get_text(strip=True)
        img = cols[0].find("img")
        flag_url = f"https:{img['src']}" if img else ""

        records.append({
            "country": country,
            "population": population,
            "date": date,
            "flag_url": flag_url
        })
    return records


def download_flag(rec: Dict[str, Any]) -> Dict[str, Any]:
    """
    Download a single flag image.

    Args:
        rec: Parsed country record.

    Returns:
        Country record with added 'flag_path' (empty on any download failure).
    """
    try:
        os.makedirs(FLAGS_DIR, exist_ok=True)
        path = os.path.join(
            FLAGS_DIR, rec["country"].replace(" ", "_") + ".png")
        if not rec["flag_url"]:
            return rec | {"flag_path": ""}
        r = requests.get(rec["flag_url"], headers={
                         'User-Agent': USER_AGENT}, timeout=5, stream=True)
        r.raise_for_status()
        with open(path, "wb") as f:
            for chunk in r.iter_content(8192):
                f.write(chunk)
        return rec | {"flag_path": path}
    except Exception:
        return rec | {"flag_path": ""}


def download_flags(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Download flag images concurrently.

    Args:
        records: Parsed country records.

    Returns:
        New list of records with added 'flag_path'.
    """
    total = len(records)
    print(f"\nDownloading flags… Total: {total}\n")

    with ThreadPoolExecutor(max_workers=30) as ex:
        futures = [ex.submit(download_flag, r) for r in records]
        records = []
        completed = 0
        for future in as_completed(futures):
            rec = future.result()
            records.append(rec)
            completed += 1
            print(f"\rDownloaded {completed}/{total} flags",
                  end="", flush=True)

    print()
    return records


def export_to_html(records: List[Dict[str, Any]], file_path: str = OUTPUT_HTML):
    """
    Export results to an HTML table with simple styling.

    Args:
        records: List of parsed country data with local flag paths.
        file_path: Target HTML file path.
    """
    style = """
    <style>
        body { font-family: Arial, sans-serif; margin: 30px; background: #fafafa; color: #222; }
        h2 { text-align: center; margin-bottom: 20px; }
        table { border-collapse: collapse; margin: auto; width: 90%; background: #fff; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background: #f4f4f4; font-weight: 600; }
        tr:nth-child(even) { background: #f9f9f9; }
        tr:hover { background: #f1f1f1; }
        img { display: block; margin: auto; }
    </style>
    """

    html = [
        "<html><head><meta charset='utf-8'><title>World Population</title>",
        style,
        "</head><body>",
        "<h2>World Population Data (Wikipedia)</h2>",
        "<table>",
        "<tr><th>Country</th><th>Population</th><th>Date</th><th>Flag</th></tr>"
    ]

    for r in records:
        flag_cell = f"<img src='{r['flag_path']}' width='40'>" if r.get(
            "flag_path") else ""
        html.append(
            f"<tr><td>{r['country']}</td>"
            f"<td align='right'>{r['population']:,}</td>"
            f"<td>{r['date']}</td>"
            f"<td>{flag_cell}</td></tr>"
        )

    html.append("</table></body></html>")

    with open(file_path, "w", encoding="utf-8") as f:
        f.write("\n".join(html))

    print(f"\nHTML output saved to: {file_path}\n")


def main():
    parser = argparse.ArgumentParser(description="Fetch and display world population data from Wikipedia.")
    parser.add_argument("--min-pop", type=int, default=0,
                        help="Minimum population threshold for filtering results.")
    args = parser.parse_args()

    html = fetch_html(WIKI_URL)
    records = parse_population_table(html)

    records = download_flags(records)

    # sort by population (descending)
    records = sorted(records, key=lambda x: x["population"], reverse=True)

    # filter by population threshold
    if args.min_pop > 0:
        records = [r for r in records if r["population"] >= args.min_pop]
        print(f"\nFiltered results: {len(records)} countries with population ≥ {args.min_pop:,}\n")

    # print results
    print("\nWorld Population Data (Wikipedia)\n")
    print(f"{'Country':<50} {'Population':>16} {'Date':>12} {'Flag Path'}")
    print("-" * 110)
    for r in records:
        print(
            f"{r['country']:<50} {r['population']:>16,} {r['date']:>12} {r['flag_path']}")

    # export results to HTML
    export_to_html(records)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("Error:", e)
        sys.exit(1)
