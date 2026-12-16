import re

import pytest

from src.companies import Companies
from src.playwright_adapter import PlaywrightPageAdapter
from src.scrape_jane_street import ScrapeJaneStreet


def test_jane_street_extracts_experienced_open_roles(page):
    page.set_content("""
        <div class="experienced-candidates-display"><div class="jobs-container">
          <a href="https://example.com/position/1/">
            <div class="experienced-candidates job open">
              <div class="position"><p> Engineer </p></div>
              <div class="city"><p> London </p></div>
            </div>
          </a>
          <a href="https://example.com/position/3/">
            <div class="experienced-candidates job open">
              <div class="position"><p> Trader </p></div>
              <div class="city"><p> New York </p></div>
            </div>
          </a>
          <div class="experienced-candidates job closed">Closed role</div>
        </div></div>
        <div class="students-and-new-grads-display"><div class="jobs-container">
          <a href="https://example.com/position/2/">
            <div class="experienced-candidates job open">
              <div class="position"><p>Graduate</p></div>
              <div class="city"><p>London</p></div>
            </div>
          </a>
        </div></div>
    """)
    assert ScrapeJaneStreet()._extract_jobs(PlaywrightPageAdapter(page), "Jane Street") == [
        {
            "company": "Jane Street", "title": "Engineer", "location": "London",
            "link": "https://example.com/position/1/",
        },
        {
            "company": "Jane Street", "title": "Trader", "location": "New York",
            "link": "https://example.com/position/3/",
        },
    ]


def test_jane_street_rejects_incomplete_listing(page):
    page.set_content("""
        <div class="experienced-candidates-display"><div class="jobs-container">
          <a href="https://example.com/position/1/">
            <div class="experienced-candidates job open">
              <div class="position"><p>Engineer</p></div>
            </div>
          </a>
        </div></div>
    """)
    with pytest.raises(ValueError, match="Incomplete Jane Street job listing"):
        ScrapeJaneStreet()._extract_jobs(PlaywrightPageAdapter(page), "Jane Street")


def test_jane_street_live(page, page_adapter):
    company = Companies.get_company("Jane Street")
    assert company in Companies.filter_companies(category="fintech")
    assert company.scraper_type is ScrapeJaneStreet and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    summary = page.locator(".experienced-candidates-display .results-summary").inner_text()
    count = re.search(r"\b(\d+)\s+jobs?\b", summary)
    assert count and len(jobs) == int(count.group(1))
    response = page.request.get("https://www.janestreet.com/jobs/main.json")
    assert response.ok
    experienced_ids = {
        str(position["id"]) for position in response.json()
        if position["availability"] == "Full-Time: Experienced"
    }
    assert jobs
    assert {job["link"].rstrip("/").rsplit("/", 1)[-1] for job in jobs} == experienced_ids
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)
