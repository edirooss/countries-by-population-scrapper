# Countries by Population

### Overview

Python script that scrapes Wikipedia’s [List of countries and dependencies by population](https://en.wikipedia.org/wiki/List_of_countries_and_dependencies_by_population).
It extracts country data, sorts by population, downloads flag images, exports results to HTML, and supports population filtering.

---

### Implementation

* **Fetch HTML:** Uses `requests` with a custom User-Agent to retrieve page content.
* **Parse Table:** `BeautifulSoup` extracts country name, population, date, and flag URL.
* **Sort & Filter:** Records are sorted by population (descending) and can be filtered with `--min-pop`.
* **Download Flags:** Concurrent flag downloads using `ThreadPoolExecutor`, saved to `flags/`.
* **Export:** Outputs a formatted HTML table (`countries_by_population.html`).

---

### Tests

Includes two tests:

* Validate parsed records.
* Confirm flag downloads and file creation.

Run tests with `pytest`:

```bash
pytest -v
```

---

### Usage

```bash
# Run normally
python main.py

# Filter by minimum population (e.g., 20 million)
python main.py --min-pop 20000000
```

---

### Project Structure

```
.
├── main.py
└── tests
    ├── test_download_flags.py
    └── test_parse_population_table.py
```

---

### Dependencies

```
requests
beautifulsoup4
pytest  # dev
```

---

### Output

* Flags saved in `flags/`
* HTML file: `countries_by_population.html`
