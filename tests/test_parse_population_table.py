from main import fetch_html, parse_population_table, WIKI_URL

def test_parse_population_table():
    """
    Fetch Wikipedia data and validate all records.
    """
    html = fetch_html(WIKI_URL)
    records = parse_population_table(html)

    # basic expectations
    assert isinstance(records, list)
    assert len(records) > 0  # should have at least one country

    for rec in records:
        assert isinstance(rec["country"], str) and rec["country"]
        assert isinstance(rec["population"], int) and rec["population"] > 0
        assert isinstance(rec["date"], str) and rec["date"]
        assert isinstance(rec["flag_url"], str)
        assert rec["flag_url"].startswith("https")
