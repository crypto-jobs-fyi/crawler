import pytest

from src.companies import Companies
from src.playwright_adapter import PlaywrightPageAdapter
from src.scrape_tether import ScrapeTether


def test_tether_extracts_jobs_and_preserves_locations(page):
    page.set_content("""
        <article data-job-card>
          <h3 class="job-card__title"><a href="https://tether.recruitee.com/o/1"> Engineer </a></h3>
          <span class="job-card__meta-item"> Remote / Dubai </span>
          <span class="job-card__meta-item">Full-time</span>
        </article>
        <article data-job-card>
          <h3 class="job-card__title"><a href="https://tether.recruitee.com/o/2">Analyst</a></h3>
          <span class="job-card__meta-item">Hybrid / London</span>
        </article>
        <a href="https://tether.recruitee.com/o/other">Other</a>
    """)
    assert ScrapeTether()._extract_jobs(PlaywrightPageAdapter(page), "Tether") == [
        {
            "company": "Tether", "title": "Engineer", "location": "Remote / Dubai",
            "link": "https://tether.recruitee.com/o/1",
        },
        {
            "company": "Tether", "title": "Analyst", "location": "Hybrid / London",
            "link": "https://tether.recruitee.com/o/2",
        },
    ]


def test_tether_rejects_incomplete_listing(page):
    page.set_content("""
        <article data-job-card>
          <h3 class="job-card__title"><a href="https://tether.recruitee.com/o/1">Engineer</a></h3>
        </article>
    """)
    with pytest.raises(ValueError, match="Incomplete Tether job listing"):
        ScrapeTether()._extract_jobs(PlaywrightPageAdapter(page), "Tether")


def test_tether_live(page, page_adapter):
    company = Companies.get_company("Tether")
    assert company in Companies.filter_companies(category="crypto")
    assert company.scraper_type is ScrapeTether and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    response = page.request.get("https://tether.recruitee.com/api/offers/")
    assert response.ok
    offers = response.json()["offers"]
    assert jobs
    assert len(jobs) == len(offers)
    assert {job["link"]: job["title"] for job in jobs} == {
        offer["careers_url"]: offer["title"].strip() for offer in offers
    }
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)
