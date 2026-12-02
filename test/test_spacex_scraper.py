import pytest

from src.companies import Companies
from src.playwright_adapter import PlaywrightPageAdapter
from src.scrape_spacex import ScrapeSpaceX


def test_spacexsi_replaces_ai_companies():
    company = Companies.get_company("SpaceXSI")
    assert company.jobs_url == "https://www.spacex.com/careers/jobs?programs=SpaceXSI"
    assert company.scraper_type is ScrapeSpaceX
    assert company.category == "ai" and company.enabled and company.headless
    assert not Companies.filter_companies_by_name("ai", ["xai", "cursor"])


def test_spacex_extracts_jobs_and_deduplicates_links(page):
    page.set_content("""
        <div>
          <a class="job-title-link" href="https://example.com/jobs/1"> Engineer </a>
          <span class="job-location"> Remote </span>
        </div>
        <div>
          <a class="job-title-link" href="https://example.com/jobs/1"> Engineer </a>
          <span class="job-location"> Remote </span>
        </div>
    """)
    jobs = ScrapeSpaceX()._extract_jobs(PlaywrightPageAdapter(page), "SpaceXSI")
    assert jobs == [{
        "company": "SpaceXSI",
        "title": "Engineer",
        "location": "Remote",
        "link": "https://example.com/jobs/1",
    }]


def test_spacex_rejects_incomplete_listing(page):
    page.set_content('<div><a class="job-title-link" href="https://example.com/jobs/1">Engineer</a></div>')
    with pytest.raises(ValueError, match="Incomplete SpaceX job listing"):
        ScrapeSpaceX()._extract_jobs(PlaywrightPageAdapter(page), "SpaceXSI")


def test_spacexsi_scraper_live(page, page_adapter):
    company = Companies.get_company("SpaceXSI")
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    assert page.url == company.jobs_url
    links = page_adapter.execute_script(
        "return Array.from(document.querySelectorAll('a.job-title-link'), link => link.href);"
    )
    assert jobs
    assert len(jobs) == len(set(links))
    assert {job["link"] for job in jobs} == set(links)
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == "SpaceXSI" and all(job.values()) for job in jobs)
