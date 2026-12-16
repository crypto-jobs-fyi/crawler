import pytest
from src.scrape_smartrecruiters import ScrapeSmartrecruiters
from src.company_item import CompanyItem
from src.scrapers import Scrapers
from src.companies import Companies




@pytest.fixture
def scraper():
    """Fixture to create a ScrapeSmartrecruiters instance."""
    return ScrapeSmartrecruiters()


@pytest.fixture
def company():
    """Fixture to create a Swissquote CompanyItem."""
    return CompanyItem("Swissquote", "https://careers.smartrecruiters.com/Swissquote", Scrapers.SMARTRECRUITERS, "https://en.swissquote.com")


def test_smartrecruiters_scraper(page_adapter, scraper, company):
    """Test Smartrecruiters scraper to verify job extraction."""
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


def test_evooq_smartrecruiters_live(page, page_adapter):
    company = Companies.get_company("Evooq")
    assert company in Companies.filter_companies(category="fintech")
    assert company.scraper_type is ScrapeSmartrecruiters and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    response = page.request.get("https://api.smartrecruiters.com/v1/companies/Evooq/postings?limit=100")
    assert response.ok
    postings = response.json()
    assert jobs
    assert len(jobs) == postings["totalFound"]
    assert {posting["id"] for posting in postings["content"]} <= {
        job["link"].rsplit("/", 1)[-1].split("-", 1)[0] for job in jobs
    }
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)
