import pytest
from src.scrape_greenhouse import ScrapeGreenhouse, get_jobs
from src.company_item import CompanyItem
from src.playwright_adapter import PlaywrightPageAdapter
from src.scrapers import Scrapers
from src.companies import Companies




@pytest.fixture
def scraper():
    """Fixture to create a ScrapeGreenhouse instance."""
    return ScrapeGreenhouse()


@pytest.fixture
def company():
    """Fixture to create a layerzerolabs CompanyItem."""
    return CompanyItem("layerzerolabs", "https://boards.greenhouse.io/layerzerolabs", Scrapers.GREENHOUSE,
                    "https://layerzero.network")

def test_greenhouse_scraper(page_adapter, scraper, company):
    """Test Greenhouse scraper with layerzerolabs to verify job extraction."""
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
        
        # Verify location cleaning worked (should not contain newlines)
        assert "\n" not in job["location"], "Location should not contain newlines"


def test_greenhouse_job_title_excludes_badge(page):
    page.set_content("""
        <table><tbody><tr class="job-post"><td><a href="https://example.com/job/1">
          <p class="body--medium">AI Engineer<span class="tag-container">New</span></p>
          <p class="body--metadata">Canada</p>
        </a></td></tr></tbody></table>
    """)
    assert get_jobs(PlaywrightPageAdapter(page), "Nexaminds") == [{
        "company": "Nexaminds", "title": "AI Engineer", "location": "Canada",
        "link": "https://example.com/job/1",
    }]


@pytest.mark.parametrize(
    ("company_name", "board", "category"),
    [
        ("chime", "chime", "fintech"),
        ("Ethos Life", "ethoslife", "fintech"),
        ("ledgy", "ledgy", "fintech"),
        ("MariaDB", "mariadbplc", "tech"),
        ("Nexaminds", "nexaminds", "ai"),
        ("Warp", "warp", "tech"),
        ("Alpaca", "alpaca", "fintech"),
        ("Eqvilent", "eqvilentjobs", "fintech"),
    ],
)
def test_configured_greenhouse_live(page, page_adapter, company_name, board, category):
    company = Companies.get_company(company_name)
    assert company in Companies.filter_companies(category=category)
    assert company.scraper_type is ScrapeGreenhouse and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    response = page.request.get(f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs")
    assert response.ok
    positions = response.json()["jobs"]
    assert jobs
    assert len(jobs) == len(positions)
    assert {job["link"] for job in jobs} == {position["absolute_url"] for position in positions}
    assert {job["link"]: job["title"] for job in jobs} == {
        position["absolute_url"]: position["title"].strip() for position in positions
    }
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)
