import json
import re
from collections import Counter

import pytest
from playwright.sync_api import expect

from src.companies import Companies
from src.playwright_adapter import PlaywrightPageAdapter
from src.scrape_lumenalta import ScrapeLumenalta


def set_jobs_data(page, jobs_data):
    record = json.dumps(["$", "main", None, {"jobsData": jobs_data}])
    stream = f"1:{record}\n"
    midpoint = len(stream) // 2
    scripts = [
        f'<script type="application/json">self.__next_f.push({json.dumps([1, chunk])})</script>'
        for chunk in (stream[:midpoint], stream[midpoint:])
    ]
    page.set_content("".join(scripts))


def test_lumenalta_extracts_both_job_groups(page):
    set_jobs_data(page, {
        "clientJobs": [{"name": " AI Engineer ", "slug": "ai-engineer-1"}],
        "companyJobs": [{"name": "Interviewer", "slug": "interviewer-2"}],
    })
    jobs = ScrapeLumenalta()._extract_jobs(
        PlaywrightPageAdapter(page), "https://lumenalta.com/remote-jobs", "Lumenalta"
    )
    assert jobs == [
        {"company": "Lumenalta", "title": "AI Engineer", "location": "Remote",
         "link": "https://lumenalta.com/jobs/ai-engineer-1"},
        {"company": "Lumenalta", "title": "Interviewer", "location": "Remote",
         "link": "https://lumenalta.com/jobs/interviewer-2"},
    ]


@pytest.mark.parametrize("jobs_data", [
    {"clientJobs": [], "companyJobs": [{"name": "Engineer"}]},
    {"clientJobs": []},
])
def test_lumenalta_rejects_incomplete_data(page, jobs_data):
    set_jobs_data(page, jobs_data)
    with pytest.raises(ValueError, match="Lumenalta job"):
        ScrapeLumenalta()._extract_jobs(
            PlaywrightPageAdapter(page), "https://lumenalta.com/remote-jobs", "Lumenalta"
        )


def test_lumenalta_live(page, page_adapter):
    company = Companies.get_company("Lumenalta")
    assert company in Companies.filter_companies(category="ai")
    assert company.scraper_type is ScrapeLumenalta and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    page.wait_for_function("""
        () => {
            const tab = Array.from(document.querySelectorAll('button'))
                .find(button => button.textContent.trim() === 'Company Work');
            return tab && Object.keys(tab).some(key => key.startsWith('__reactProps$'));
        }
    """)
    titles = []
    title_selector = '[class*="open-roles_jobName__"]'
    for tab in ("Client Work", "Company Work"):
        previous_first = page.locator(title_selector).first.element_handle() if titles else None
        tab_button = page.get_by_role("button", name=tab, exact=True)
        tab_button.click()
        expect(tab_button).to_have_class(re.compile(r"tabs_isActive"))
        if previous_first:
            page.wait_for_function("(old) => !old.isConnected", arg=previous_first)
        load_more = page.get_by_role("button", name=re.compile(r"^Load \d+ more$"))
        while load_more.count():
            previous_count = page.locator(title_selector).count()
            load_more.click()
            page.wait_for_function(
                "(previous) => document.querySelectorAll('[class*=\"open-roles_jobName__\"]').length > previous",
                arg=previous_count,
            )
        titles.extend(page.locator(title_selector).all_inner_texts())

    assert jobs
    assert Counter(job["title"] for job in jobs) == Counter(titles)
    assert len({job["link"] for job in jobs}) == len(jobs)
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)
    response = page.goto(jobs[0]["link"], wait_until="domcontentloaded")
    assert response and response.ok
    assert jobs[0]["title"] in page.locator("body").inner_text()
