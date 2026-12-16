from urllib.parse import urlsplit

import pytest

from src.companies import Companies
from src.playwright_adapter import PlaywrightPageAdapter
from src.scrape_comeet import ScrapeComeet


def test_comeet_extracts_positions_and_removes_embed_parameters(page):
    page.set_content("""
        <a class="positionItem" href="https://www.comeet.com/jobs/example/1?embedded=true">
          <span class="positionTitle"><span class="positionLink"> Engineer </span></span>
          <ul class="positionDetails"><li><i class="fa fa-map-marker"></i> London </li>
            <li>Senior</li></ul>
        </a>
        <a class="positionItem" href="https://www.comeet.com/jobs/example/2?source=career">
          <span class="positionTitle"><span class="positionLink">Engineer</span></span>
          <ul class="positionDetails"><li><i class="fa fa-map-marker"></i> Poland </li></ul>
        </a>
        <a href="https://example.com/other">Other</a>
    """)
    assert ScrapeComeet()._extract_jobs(PlaywrightPageAdapter(page), "CommIT") == [
        {"company": "CommIT", "title": "Engineer", "location": "London",
         "link": "https://www.comeet.com/jobs/example/1"},
        {"company": "CommIT", "title": "Engineer", "location": "Poland",
         "link": "https://www.comeet.com/jobs/example/2"},
    ]


def test_comeet_rejects_incomplete_listing(page):
    page.set_content("""
        <a class="positionItem" href="https://example.com/job">
          <span class="positionTitle"><span class="positionLink">Engineer</span></span>
        </a>
    """)
    with pytest.raises(ValueError, match="Incomplete Comeet job listing"):
        ScrapeComeet()._extract_jobs(PlaywrightPageAdapter(page), "CommIT")


def test_comeet_live(page, page_adapter):
    company = Companies.get_company("CommIT")
    assert company in Companies.filter_companies(category="tech")
    assert company.scraper_type is ScrapeComeet and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    positions = page.frame_locator('#career-sec iframe[src*="comeet."]').locator("a.positionItem")
    assert jobs and len(jobs) == positions.count()
    assert len({job["link"] for job in jobs}) == len(jobs)
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)
    assert all(not urlsplit(job["link"]).query for job in jobs)
    response = page.goto(jobs[0]["link"], wait_until="domcontentloaded")
    assert response and response.ok
    assert jobs[0]["title"] in page.locator("body").inner_text()
