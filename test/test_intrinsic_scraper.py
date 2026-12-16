import pytest

from src.companies import Companies
from src.playwright_adapter import PlaywrightPageAdapter
from src.scrape_intrinsic import ScrapeIntrinsic


def test_intrinsic_extracts_open_roles_not_templates_or_prospects(page):
    page.set_content("""
        <ul data-intr-gh="role-list">
          <li data-intr-gh="role-template"><h3 data-intr-gh="job-header">Placeholder</h3></li>
          <li><h3 data-intr-gh="job-header"> Engineer </h3>
            <div data-intr-gh="job-location"> Munich </div>
            <a data-intr-gh="job-cta" href="https://example.com/jobs/1">Apply</a></li>
        </ul>
        <ul data-intr-gh="prospect-list"><li>
          <h3 data-intr-gh="job-header">General interest</h3>
          <div data-intr-gh="job-location">Remote</div>
          <a data-intr-gh="job-cta" href="https://example.com/jobs/2">Apply</a>
        </li></ul>
    """)
    assert ScrapeIntrinsic()._extract_jobs(PlaywrightPageAdapter(page), "Intrinsic") == [{
        "company": "Intrinsic", "title": "Engineer", "location": "Munich",
        "link": "https://example.com/jobs/1",
    }]


def test_intrinsic_rejects_incomplete_listing(page):
    page.set_content('<ul data-intr-gh="role-list"><li><h3 data-intr-gh="job-header">Engineer</h3></li></ul>')
    with pytest.raises(ValueError, match="Incomplete Intrinsic job listing"):
        ScrapeIntrinsic()._extract_jobs(PlaywrightPageAdapter(page), "Intrinsic")


def test_intrinsic_live(page, page_adapter):
    company = Companies.get_company("Intrinsic")
    assert company in Companies.filter_companies(category="ai")
    assert company.scraper_type is ScrapeIntrinsic and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    response = page.request.get("https://boards-api.greenhouse.io/v1/boards/intrinsicrobotics/jobs")
    assert response.ok
    positions = [job for job in response.json()["jobs"] if job["internal_job_id"] is not None]
    assert jobs
    assert len(jobs) == len(positions)
    assert {job["link"].split("/jobs/")[-1].split("?")[0] for job in jobs} == {
        str(position["id"]) for position in positions
    }
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)
