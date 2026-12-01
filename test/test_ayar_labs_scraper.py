import pytest

from src.company_item import CompanyItem
from src.scrape_ayar_labs import ScrapeAyarLabs
from src.scrapers import Scrapers


@pytest.fixture
def scraper():
    return ScrapeAyarLabs()


@pytest.fixture
def company():
    return CompanyItem(
        "Ayar Labs",
        "https://ayarlabs.com/careers/",
        Scrapers.AYAR_LABS,
        "https://ayarlabs.com",
    )


def test_ayar_labs_scraper(page_adapter, scraper, company):
    jobs = scraper.getJobs(page_adapter, company.jobs_url, company.company_name)

    assert jobs
    for job in jobs:
        assert job["company"] == company.company_name
        assert job["title"]
        assert job["location"]
        assert job["link"].startswith("https://ayarlabs.com/careers/job/")
