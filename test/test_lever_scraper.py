
import pytest
from src.scrape_lever import ScrapeLever
from src.company_item import CompanyItem
from src.scrapers import Scrapers
from src.companies import Companies




@pytest.fixture
def scraper():
    """Fixture to create a ScrapeLever instance."""
    return ScrapeLever()


@pytest.fixture
def company():
    """Fixture to create an Oxylabs CompanyItem."""
    return CompanyItem("oxylabs", "https://jobs.lever.co/oxylabs", Scrapers.LEVER, "https://www.oxylabs.io")


def test_lever_scraper(page_adapter, scraper, company):
    """Test Lever scraper with Oxylabs to verify job extraction."""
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


def test_openx_lever_live(page, page_adapter):
    company = Companies.get_company("OpenX")
    assert company in Companies.filter_companies(category="tech")
    assert company.scraper_type is ScrapeLever and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    response = page.request.get("https://api.lever.co/v0/postings/openx?mode=json")
    assert response.ok
    postings = response.json()
    assert jobs
    assert len(jobs) == len(postings)
    assert {job["link"] for job in jobs} == {posting["hostedUrl"] for posting in postings}
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)
