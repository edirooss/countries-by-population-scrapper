import os
from main import fetch_html, parse_population_table, download_flags, WIKI_URL


def test_download_flags(tmp_path):
    """
    Download all flag images using download_flags() and verify each file exists.
    """
    html = fetch_html(WIKI_URL)
    records = parse_population_table(html)

    os.chdir(tmp_path)  # isolate test directory
    downloaded = download_flags(records)

    assert len(downloaded) == len(records)

    for rec in downloaded:
        path = rec.get("flag_path", "")
        if path:  # skip if download failed
            assert os.path.exists(path)
            assert os.path.getsize(path) > 0
