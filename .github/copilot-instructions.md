# GitHub Copilot Instructions for crypto-jobs-crawler

This repository is a Python-based web crawler designed to scrape job listings from various crypto and AI company websites and ATS (Applicant Tracking Systems) like Ashby, Greenhouse, and Lever.

## Architecture & Core Components

- **Orchestration**: The entry points are `crawler_*.py` files (e.g., `crawler_ai.py`, `crawler_tech.py`). These scripts configure the Playwright runner, iterate through company lists, and invoke the appropriate scrapers.
- **Scraper Interface**: All scrapers must inherit from the `ScrapeIt` abstract base class defined in `src/scrape_it.py`.
  - **Required Method**: `getJobs(self, page, web_page, company) -> list`
  - **Output**: Returns a list of dictionaries, each containing `company`, `title`, `location`, and `link`.
- **Data Models**:
  - `CompanyItem` (`src/company_item.py`): A dataclass defining a target company, its jobs URL, and the scraper class to use.
- **Company Configuration**: `companies.json` defines companies. `src/companies.py` loads them as `CompanyItem` objects and resolves scraper names through `src/scrapers.py`.
- **Data Storage**: Results are written to JSON files (e.g., `ai_jobs.json`, `ai_current_jobs.json`) using static methods in `ScrapeIt`.

## Development Workflow

### Environment Setup
1.  Create and activate a virtual environment:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

### Running Crawlers
Run a specific crawler script from the root directory:
```bash
python crawler_ai.py
```
*Note: The crawlers run in headless mode by default. Use a headed entry point
or set `headless=False` on the Playwright runner to debug visually.*

### Testing
Tests are located in the `test/` directory and use `pytest`.
- Run all tests:
  ```bash
  pytest
  ```
- Run a specific test file:
  ```bash
  pytest test/test_greenhouse_scraper.py
  ```

## Coding Conventions

### Creating a New Scraper
1.  Create a new file `src/scrape_<name>.py`.
2.  Define a class inheriting from `ScrapeIt`.
3.  Implement the `getJobs` method.
4.  Use the Playwright page adapter or native Playwright locators to navigate and extract data.
5.  Make the scraper work in headless Chromium. Do not add a headed-only
    scraper or set `headless=False` for a new company.
6.  Add a test in `test/test_<name>_scraper.py` using the pytest-playwright
    `page` fixture. Live scraper tests must use the real target page and must
    not mock network responses; run them with `--run-live`.
7.  **Example Pattern**:
    ```python
    from src.scrape_it import ScrapeIt
    from src.playwright_adapter import By

    class ScrapeMyATS(ScrapeIt):
        name = 'MY_ATS'

        def getJobs(self, page, web_page, company) -> list:
            page.get(web_page)
            # ... scraping logic ...
            return result # list of dicts
    ```

### Adding a Company
1.  Check `companies.json` for an existing company name or jobs URL.
2.  Add an entry with `name`, `jobs_url`, `company_url`, `category` (`ai`, `crypto`,
    `fintech`, or `tech`), and the registered scraper's enum name as `scraper`.
    Set `enabled` and `headless` to `true` for new companies.
3.  Reuse a scraper from `src/scrapers.py` when possible. For an unsupported
    provider, create a scraper and register it in `src/scrapers.py`.

### Error Handling
- Scrapers should be robust. If a specific company fails, the main loop in `crawler_*.py` catches the exception and continues to the next company.
- Use Playwright locator auto-waiting or explicit waits to handle dynamic content loading.

### Dependencies
- **Playwright**: Used for all browser automation.
- **Docker**: A `Dockerfile` is provided for containerized execution.
