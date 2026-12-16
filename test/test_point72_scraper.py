import re

import pytest

from src.companies import Companies
from src.playwright_adapter import PlaywrightPageAdapter
from src.scrape_point72 import ScrapePoint72


def test_point72_extracts_all_listings_including_hidden_roles(page):
    page.set_content("""
        <div id="cs-jobs-count-container">2 Open Roles</div>
        <div id="pagination2"><ul id="itemContainer">
          <div class="thumbnail"><li>
            <a class="job-name" href="https://careers.point72.com/CSJobDetail?jobCode=1"> Engineer </a>
            <p><span class="job-location-place">New York</span> |
               <span class="job-location-place"> Stamford </span></p>
          </li></div>
          <div class="thumbnail" style="display:none"><li>
            <a class="job-name" href="https://example.com/apply"> Analyst </a>
            <p><span class="job-location-place">London</span></p>
          </li></div>
        </ul></div>
    """)
    adapter = PlaywrightPageAdapter(page)
    scraper = ScrapePoint72()
    assert scraper._listings_ready(adapter)
    assert scraper._extract_jobs(adapter, "Point72") == [
        {
            "company": "Point72", "title": "Engineer", "location": "New York | Stamford",
            "link": "https://careers.point72.com/CSJobDetail?jobCode=1",
        },
        {
            "company": "Point72", "title": "Analyst", "location": "London",
            "link": "https://example.com/apply",
        },
    ]
    page.locator("#cs-jobs-count-container").evaluate("(el) => el.textContent = '3 Open Roles'")
    assert not scraper._listings_ready(adapter)


def test_point72_rejects_incomplete_listing(page):
    page.set_content("""
        <div id="pagination2"><ul id="itemContainer"><div class="thumbnail"><li>
          <a class="job-name" href="https://example.com/1">Engineer</a>
        </li></div></ul></div>
    """)
    with pytest.raises(ValueError, match="Incomplete Point72 job listing"):
        ScrapePoint72()._extract_jobs(PlaywrightPageAdapter(page), "Point72")


def test_point72_live(page, page_adapter):
    company = Companies.get_company("Point72")
    assert company in Companies.filter_companies(category="fintech")
    assert company.scraper_type is ScrapePoint72 and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    count_text = page.locator("#cs-jobs-count-container").inner_text()
    count = re.fullmatch(r"(\d+)\s+Open Roles", count_text.strip())
    assert count and len(jobs) == int(count.group(1))
    assert len(jobs) == page.evaluate("CSSearchModule.allJobs.length")
    assert jobs
    assert len({job["link"] for job in jobs}) == len(jobs)
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)
    response = page.goto(jobs[0]["link"], wait_until="domcontentloaded")
    assert response and response.ok
    assert jobs[0]["title"].lower() in page.locator("body").inner_text().lower()
