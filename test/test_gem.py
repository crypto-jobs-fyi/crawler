import pytest
from src.scrape_gem import ScrapeGem
from src.company_item import CompanyItem
from src.scrapers import Scrapers
from src.companies import Companies




@pytest.fixture
def scraper():
    """Fixture to create a ScrapeGem instance."""
    return ScrapeGem()


@pytest.fixture
def company():
    """Fixture to create a Soundhound CompanyItem."""
    return CompanyItem('dragonflycapital', 'https://jobs.gem.com/dragonfly-careers', Scrapers.GEM,
                'https://www.dragonfly.xyz')


def test_gem_scraper(page_adapter, scraper, company):
    """Test Gem scraper with Soundhound to verify job extraction."""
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


def test_11x_gem_live(page, page_adapter):
    company = Companies.get_company("11x")
    assert company in Companies.filter_companies(category="tech")
    assert company.scraper_type is ScrapeGem and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    links = page.locator('a[class*=jobPostingLink]').evaluate_all(
        "(cards) => cards.map(card => card.href)"
    )
    assert jobs
    assert len(jobs) == len(links)
    assert {job["link"] for job in jobs} == set(links)
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)
