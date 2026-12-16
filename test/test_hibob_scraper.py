import pytest
from playwright.sync_api import expect

from src.companies import Companies
from src.scrape_hibob import ScrapeHiBob


def test_hibob_extracts_jobs_and_preserves_workspace_type():
    positions = [
        {"id": "job-1", "title": " Engineer ", "site": " UK ", "workspaceType": "Hybrid"},
        {"id": "job-2", "title": "Analyst", "site": "US", "workspaceType": None},
    ]
    assert ScrapeHiBob()._extract_jobs(
        positions, "Digital Asset", "https://digitalasset.careers.hibob.com/jobs"
    ) == [
        {
            "company": "Digital Asset", "title": "Engineer", "location": "UK, Hybrid",
            "link": "https://digitalasset.careers.hibob.com/jobs/job-1",
        },
        {
            "company": "Digital Asset", "title": "Analyst", "location": "US",
            "link": "https://digitalasset.careers.hibob.com/jobs/job-2",
        },
    ]


def test_hibob_rejects_missing_location():
    positions = [{"id": "job-1", "title": "Engineer", "site": ""}]
    with pytest.raises(ValueError, match="Incomplete HiBob job listing"):
        ScrapeHiBob()._extract_jobs(positions, "Digital Asset", "https://example.com/jobs")


def test_digital_asset_hibob_live(page, page_adapter):
    company = Companies.get_company("Digital Asset")
    assert company in Companies.filter_companies(category="crypto")
    assert company.scraper_type is ScrapeHiBob and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    total = page.get_by_text("Total:", exact=False).inner_text()
    assert jobs and len(jobs) == int(total.split(":")[1])
    positions = page.evaluate("""async () => {
        const response = await fetch('/api/job-ad');
        if (!response.ok) throw new Error(`HiBob request failed: ${response.status}`);
        return (await response.json()).jobAdDetails;
    }""")
    assert len(jobs) == len(positions)
    assert {job["link"].rsplit("/", 1)[-1] for job in jobs} == {
        position["id"] for position in positions
    }
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)

    page.goto(jobs[0]["link"], wait_until="domcontentloaded")
    expect(page.get_by_text(jobs[0]["title"], exact=True).first).to_be_visible()
