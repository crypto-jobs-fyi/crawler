# Run: pytest -q -s --run-live test/test_gate_scraper.py

import json
import runpy
import time
from unittest.mock import patch

import pytest

from src.companies import Companies
from src.playwright_adapter import PlaywrightPageAdapter
from src.playwright_crawler_runner import PlaywrightCrawlerRunner
from src.scrape_gate import ScrapeGate


def test_gate_waits_for_page_to_load(page, monkeypatch):
    page.set_content("""
        <script>
          setTimeout(() => {
            document.body.innerHTML = `
              <a href="/careers/jobs/engineer">
                <h3>Engineer</h3><p>Engineering | Remote</p>
              </a>`;
          }, 1000);
        </script>
    """)
    adapter = PlaywrightPageAdapter(page)
    monkeypatch.setattr(adapter, "get", lambda url: None)
    started = time.monotonic()

    jobs = ScrapeGate().getJobs(adapter, "https://www.gate.com/careers/jobs", "gate.io")

    assert time.monotonic() - started >= 5
    assert len(jobs) == 1
    assert jobs[0]["title"] == "Engineer"
    assert jobs[0]["location"] == "Remote"


def test_gate_is_routed_to_headed_chrome():
    company = Companies.get_company("gate.io")
    assert company.enabled and not company.headless
    with patch("src.playwright_crawler_runner.PlaywrightCrawlerRunner") as runner:
        runpy.run_path("crypto_crawler_headed.py")

    runner.assert_called_once_with(
        "headed_crypto_jobs.json", "headed_crypto_current_jobs.json",
        headless=False, browser_channel="chrome",
    )
    companies = runner.return_value.run.call_args.args[0]
    assert company in companies
    assert company.scraper_type is ScrapeGate


def test_gate_scraper(playwright, request, tmp_path):
    if not request.config.getoption("--run-live"):
        pytest.skip("Live scraper test; pass --run-live to execute it.")
    company = Companies.get_company("gate.io")
    runner = PlaywrightCrawlerRunner(
        str(tmp_path / "jobs.json"), str(tmp_path / "current.json"),
        headless=False, browser_channel="chrome",
    )
    browser = runner._launch_browser(playwright)
    try:
        runner._scrape_company(browser, company, "live Gate test")
    finally:
        browser.close()

    with (tmp_path / "jobs.json").open() as file:
        jobs = json.load(file).get("data", [])
    with (tmp_path / "current.json").open() as file:
        current = json.load(file)

    assert jobs
    assert current[company.company_name] == len(jobs)
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(
        job["company"] == company.company_name and job["title"] and job["location"]
        and job["link"].startswith("https://www.gate.com/careers/jobs/")
        for job in jobs
    )
