import re

import pytest
from src.companies import Companies
from src.playwright_adapter import PlaywrightPageAdapter
from src.scrape_workable import ScrapeWorkable
from src.company_item import CompanyItem
from src.scrapers import Scrapers




@pytest.fixture
def scraper():
    """Fixture to create a ScrapeWorkable instance."""
    return ScrapeWorkable()


@pytest.fixture
def company():
    """Fixture to create an Almanak CompanyItem."""
    return CompanyItem('crypto-finance', 'https://apply.workable.com/crypto-finance', Scrapers.WORKABLE, 'https://www.crypto-finance.com')


def test_workable_scraper(page_adapter, scraper, company):
    """Test Workable scraper to verify job extraction."""
    # Act
    jobs = scraper.getJobs(page_adapter, company.jobs_url, company.company_name)
    
    # Assert
    assert isinstance(jobs, list), "getJobs should return a list"
    assert len(jobs) > 0, f"Expected jobs for {company.company_name}, but got none"
    
    # Verify structure of each job
    for job in jobs:
        print(job)
        assert "company" in job, "Job missing 'company' field"
        assert "title" in job, "Job missing 'title' field"
        assert "link" in job, "Job missing 'link' field"
        assert "location" in job, "Job missing 'location' field"
        
        assert job["company"] == company.company_name, f"Company name mismatch"
        assert isinstance(job["title"], str) and len(job["title"]) > 0, "Job title should be non-empty string"
        assert job["link"].startswith("http"), "Job link should be a valid URL"
        assert isinstance(job["location"], str) and len(job["location"]) > 0, "Location should be non-empty string"


def test_workable_waits_for_filter_reload_and_extracts_locations(page, monkeypatch, scraper):
    page.set_content("""
        <a data-ui="clear-filters" href="#">Clear filters</a>
        <ul id="jobs">
          <li data-ui="job-opening"><a href="https://example.com/old"></a></li>
        </ul>
        <script>
          document.querySelector('[data-ui="clear-filters"]').addEventListener('click', event => {
            event.preventDefault();
            document.querySelector('#jobs').innerHTML = '';
            setTimeout(() => {
              document.querySelector('#jobs').innerHTML = `
                <li data-ui="job-opening">
                  <a href="https://example.com/new"></a>
                  <h3 data-id="job-item">Engineer</h3>
                  <span data-ui="job-workplace">Remote</span>
                  <div data-ui="job-location">Zürich, Switzerland<br>London, United Kingdom</div>
                </li>`;
            }, 300);
          });
        </script>
    """)
    adapter = PlaywrightPageAdapter(page)
    monkeypatch.setattr(adapter, "get", lambda url: None)

    jobs = scraper.getJobs(adapter, "https://example.com", "Example")

    assert len(jobs) == 1
    assert jobs[0]["link"] == "https://example.com/new"
    assert jobs[0]["title"] == "Engineer"
    assert all(value in jobs[0]["location"] for value in ("Zürich", "Switzerland", "London", "United Kingdom", "REMOTE"))
    assert "\n" not in jobs[0]["location"]


def test_workable_filter_reload_can_finish_with_no_jobs(page, monkeypatch, scraper):
    page.set_content("""
        <a data-ui="clear-filters" href="#">Clear filters</a>
        <div id="jobs"></div>
        <script>
          document.querySelector('[data-ui="clear-filters"]').addEventListener('click', event => {
            event.preventDefault();
            setTimeout(() => {
              document.querySelector('#jobs').textContent = 'Sorry, no job openings at the moment.';
            }, 300);
          });
        </script>
    """)
    adapter = PlaywrightPageAdapter(page)
    monkeypatch.setattr(adapter, "get", lambda url: None)

    assert scraper.getJobs(adapter, "https://example.com", "Example") == []


def test_g20_workable_scraper_live(page, page_adapter):
    company = Companies.get_company("G-20.Group")
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)
    count_text = page.get_by_text(re.compile(r"^\d+ jobs?$")).inner_text()
    links = page.locator('li[data-ui^="job"] a').evaluate_all("(links) => links.map(link => link.href)")

    assert jobs
    assert len(jobs) == len(links) == int(count_text.split()[0])
    assert {job["link"] for job in jobs} == set(links)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)
