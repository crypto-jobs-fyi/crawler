import logging
from urllib.parse import quote

import pytest
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from src.scrape_ashbyhq import ScrapeAshbyhq
from src.companies import Companies
from src.company_item import CompanyItem
from src.playwright_adapter import PlaywrightPageAdapter
from src.scrapers import Scrapers




@pytest.fixture
def scraper():
    """Fixture to create a ScrapeAshbyhq instance."""
    return ScrapeAshbyhq()


@pytest.fixture
def company():
    """Fixture to create a Nethermind CompanyItem."""
    return CompanyItem("nethermind", "https://jobs.ashbyhq.com/nethermind", Scrapers.ASHBYHQ, "https://nethermind.io")


def test_ashbyhq_scraper_nethermind(page_adapter, scraper, company):
    """Test AshbyHQ scraper with Nethermind to verify job extraction."""
    # Act
    jobs = scraper.getJobs(page_adapter, company.jobs_url, company.company_name)
    
    # Assert
    assert isinstance(jobs, list), "getJobs should return a list"
    assert len(jobs) > 0, f"Expected jobs for {company.company_name}, but got none"
    
    # Verify structure of each job
    for job in jobs:
        assert "company" in job, "Job missing 'company' field"
        assert "title" in job, "Job missing 'title' field"
        assert "link" in job, "Job missing 'link' field"
        assert "location" in job, "Job missing 'location' field"
        
        assert job["company"] == company.company_name, f"Company name mismatch"
        assert isinstance(job["title"], str) and len(job["title"]) > 0, "Job title should be non-empty string"
        assert job["link"].startswith("http"), "Job link should be a valid URL"
        assert isinstance(job["location"], str) and len(job["location"]) > 0, "Location should be non-empty string"
        
        # Verify location cleaning worked (should not contain newlines)
        assert "\n" not in job["location"], "Location should not contain newlines"
        
        # Verify link contains ashbyhq
        assert "ashbyhq.com" in job["link"], "Job link should be from AshbyHQ"


class DisappearingAshbyPage(PlaywrightPageAdapter):
    def __init__(self, page, missing_index):
        super().__init__(page)
        self.missing_index = missing_index

    def implicitly_wait(self, seconds):
        super().implicitly_wait(0.1)

    def find_elements(self, by, value):
        elements = super().find_elements(by, value)
        if value == ScrapeAshbyhq._job_locator and elements:
            self._page.locator(value).nth(self.missing_index).evaluate(
                "(element) => element.remove()"
            )
        return elements


def ashby_page_url(job_count):
    cards = "".join(
        f'<a href="https://jobs.ashbyhq.com/example/{index}">'
        f'<h3 class="ashby-job-posting-brief-title">Job {index}</h3>'
        '<div class="details_test"><p>Engineering • London • Full time</p></div>'
        '</a>'
        for index in range(job_count)
    )
    return "data:text/html;charset=utf-8," + quote(cards)


def test_ashby_returns_extracted_jobs_after_listing_timeout(page, caplog):
    adapter = DisappearingAshbyPage(page, missing_index=1)
    with caplog.at_level(logging.WARNING):
        jobs = ScrapeAshbyhq().getJobs(adapter, ashby_page_url(2), "example")

    assert jobs == [{
        "company": "example",
        "title": "Job 0",
        "location": "London",
        "link": "https://jobs.ashbyhq.com/example/0",
    }]
    assert any(record.levelno == logging.WARNING and record.jobs_scraped == 1 for record in caplog.records)


def test_ashby_propagates_timeout_when_no_job_was_extracted(page):
    adapter = DisappearingAshbyPage(page, missing_index=0)
    with pytest.raises(PlaywrightTimeoutError):
        ScrapeAshbyhq().getJobs(adapter, ashby_page_url(1), "example")


def test_ashby_uipath_live(page_adapter):
    jobs = ScrapeAshbyhq().getJobs(page_adapter, "https://jobs.ashbyhq.com/uipath", "uipath")
    assert jobs
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == "uipath" and all(job.values()) for job in jobs)


def test_ashby_odyssey_live(page, page_adapter):
    company = Companies.get_company("Odyssey")
    assert company in Companies.filter_companies(category="ai")
    assert company.scraper_type is ScrapeAshbyhq and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)
    links = page.locator(ScrapeAshbyhq._job_locator).evaluate_all(
        "(cards) => cards.map(card => card.href)"
    )
    assert jobs
    assert len(jobs) == len(links)
    assert {job["link"] for job in jobs} == set(links)
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)


@pytest.mark.parametrize(
    ("company_name", "board", "category"),
    [
        ("Synthesia", "synthesia", "tech"),
        ("TigerData", "TigerData", "tech"),
        ("Payscale", "Payscale", "fintech"),
        ("Invert", "invert", "tech"),
        ("Gallatin", "gallatin", "ai"),
        ("Neural Concept", "neuralconcept", "ai"),
    ],
)
def test_ashby_configured_live(page, page_adapter, company_name, board, category):
    company = Companies.get_company(company_name)
    assert company in Companies.filter_companies(category=category)
    assert company.scraper_type is ScrapeAshbyhq and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)
    response = page.request.get(f"https://api.ashbyhq.com/posting-api/job-board/{board}")
    assert response.ok
    positions = [job for job in response.json()["jobs"] if job.get("isListed") is not False]
    assert jobs
    assert len(jobs) == len(positions)
    assert {job["link"] for job in jobs} == {position["jobUrl"] for position in positions}
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)
