import re

import pytest

from src.companies import Companies
from src.playwright_adapter import PlaywrightPageAdapter
from src.scrape_teamtailor import ScrapeTeamtailor


def test_teamtailor_extracts_locations_with_optional_department_and_remote(page):
    page.set_content("""
        <ul>
          <li><a href="https://example.com/jobs/1">Engineer</a>
            <div><span>Engineering</span><span>·</span><span>Worldwide</span>
              <span>·</span><span>Fully Remote</span></div></li>
          <li><a href="https://example.com/jobs/2">Analyst</a>
            <div><span>Worldwide</span><span>·</span><span>Fully Remote</span></div></li>
          <li><a href="https://example.com/jobs/3">Lawyer</a>
            <div><span>Legal</span><span>·</span><span>Serbia</span></div></li>
        </ul>
    """)
    jobs = ScrapeTeamtailor()._extract_jobs(PlaywrightPageAdapter(page), "SDG")
    assert [job["location"] for job in jobs] == [
        "Worldwide · Fully Remote", "Worldwide · Fully Remote", "Serbia"
    ]
    assert [job["title"] for job in jobs] == ["Engineer", "Analyst", "Lawyer"]


def test_teamtailor_rejects_incomplete_listing(page):
    page.set_content('<ul><li><a href="https://example.com/jobs/1">Engineer</a><div></div></li></ul>')
    with pytest.raises(ValueError, match="Incomplete Teamtailor job listing"):
        ScrapeTeamtailor()._extract_jobs(PlaywrightPageAdapter(page), "SDG")


def test_social_discovery_group_scraper_live(page, page_adapter):
    company = Companies.get_company("Social Discovery Group")
    assert company in Companies.filter_companies(category="tech")
    assert company.scraper_type is ScrapeTeamtailor and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    links = page.locator('li a[href*="/jobs/"]').evaluate_all("(links) => links.map(link => link.href)")
    count_text = page.get_by_role("heading", name=re.compile(r"^\d+ jobs?$")).inner_text()
    assert jobs
    assert {job["link"] for job in jobs} == set(links)
    assert len(jobs) == len(links) == int(count_text.split()[0])
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)
