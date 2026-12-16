import re

import pytest

from src.companies import Companies
from src.playwright_adapter import PlaywrightPageAdapter
from src.scrape_atlassian import ScrapeAtlassian


def test_atlassian_extracts_listings_with_missing_locations(page):
    page.set_content("""
        <table><tbody>
          <tr><td><a data-event-container="careersGallery"
            href="https://www.atlassian.com/company/careers/details/1"> Engineer </a></td>
            <td> London or Remote </td></tr>
          <tr><td><a data-event-container="careersGallery"
            href="https://www.atlassian.com/company/careers/details/2"> Designer </a></td>
            <td></td></tr>
          <tr><td><a href="https://example.com/other">Other</a></td><td>Other</td></tr>
        </tbody></table>
    """)
    assert ScrapeAtlassian()._extract_jobs(PlaywrightPageAdapter(page), "Atlassian") == [
        {
            "company": "Atlassian", "title": "Engineer", "location": "London or Remote",
            "link": "https://www.atlassian.com/company/careers/details/1",
        },
        {
            "company": "Atlassian", "title": "Designer", "location": "",
            "link": "https://www.atlassian.com/company/careers/details/2",
        },
    ]


def test_atlassian_rejects_malformed_listing(page):
    page.set_content("""
        <table><tbody><tr><td>
          <a data-event-container="careersGallery"
            href="https://www.atlassian.com/company/careers/details/1">Engineer</a>
        </td></tr></tbody></table>
    """)
    with pytest.raises(ValueError, match="Incomplete Atlassian job listing"):
        ScrapeAtlassian()._extract_jobs(PlaywrightPageAdapter(page), "Atlassian")


def test_atlassian_live(page, page_adapter):
    company = Companies.get_company("Atlassian")
    assert company in Companies.filter_companies(category="tech")
    assert company.scraper_type is ScrapeAtlassian and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    summary = page.get_by_text(re.compile(r"^\s*\d+\s+jobs?\s*$", re.IGNORECASE)).inner_text()
    assert len(jobs) == int(summary.split()[0])
    links = page.locator(
        'a[data-event-container="careersGallery"][href*="/company/careers/details/"]'
    ).evaluate_all("(elements) => elements.map(element => element.href)")
    assert jobs
    assert {job["link"] for job in jobs} == set(links)
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and job["title"] and job["link"] for job in jobs)
