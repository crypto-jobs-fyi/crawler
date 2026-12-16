import pytest

from src.companies import Companies
from src.playwright_adapter import PlaywrightPageAdapter
from src.scrape_lm_studio import ScrapeLMStudio


def test_lm_studio_extracts_open_roles(page):
    page.set_content("""
        <section aria-labelledby="open-roles-title"><ul>
          <li><a href="https://lmstudio.ai/careers/engineer">
            <h3> Engineer </h3>
            <p><span>Engineering</span><span aria-hidden="true">•</span><span> New York City </span></p>
          </a></li>
          <li><a href="https://lmstudio.ai/careers/designer">
            <h3>Designer</h3>
            <p><span>Design</span><span aria-hidden="true">•</span><span>Remote</span></p>
          </a></li>
        </ul></section>
        <a href="https://lmstudio.ai/careers/other">Other link</a>
    """)
    assert ScrapeLMStudio()._extract_jobs(PlaywrightPageAdapter(page), "LM Studio") == [
        {
            "company": "LM Studio", "title": "Engineer", "location": "New York City",
            "link": "https://lmstudio.ai/careers/engineer",
        },
        {
            "company": "LM Studio", "title": "Designer", "location": "Remote",
            "link": "https://lmstudio.ai/careers/designer",
        },
    ]


def test_lm_studio_rejects_missing_location(page):
    page.set_content("""
        <section aria-labelledby="open-roles-title"><ul>
          <li><a href="https://lmstudio.ai/careers/engineer">
            <h3>Engineer</h3><p><span>Engineering</span></p>
          </a></li>
        </ul></section>
    """)
    with pytest.raises(ValueError, match="Incomplete LM Studio job listing"):
        ScrapeLMStudio()._extract_jobs(PlaywrightPageAdapter(page), "LM Studio")


def test_lm_studio_live(page, page_adapter):
    company = Companies.get_company("LM Studio")
    assert company in Companies.filter_companies(category="ai")
    assert company.scraper_type is ScrapeLMStudio and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    links = page.locator('section[aria-labelledby="open-roles-title"] li a').evaluate_all(
        "(links) => links.map(link => link.href)"
    )
    assert jobs
    assert len(jobs) == len(links)
    assert {job["link"] for job in jobs} == set(links)
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)
