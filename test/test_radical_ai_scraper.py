# Run: pytest -q -s --run-live test/test_radical_ai_scraper.py

import json
import re

import pytest

from src.companies import Companies
from src.playwright_adapter import PlaywrightPageAdapter
from src.scrape_radical_ai import ScrapeRadicalAI


def test_nodi_loads_all_pages(page):
    page.set_content("""
        <div id="jobs">
          <a href="/jobs/public/1"><span><span>First</span><span><span>London</span></span></span></a>
        </div>
        <button onclick="loadMore()">Load More</button>
        <script>
          let next = 2;
          function loadMore() {
            setTimeout(() => {
              const link = document.createElement('a');
              link.href = '/jobs/public/' + next;
              link.innerHTML = '<span><span>Role ' + next +
                '</span><span><span>Remote</span></span></span>';
              document.querySelector('#jobs').appendChild(link);
              if (++next === 4) document.querySelector('button').remove();
            }, 50);
          }
        </script>
    """)
    adapter = PlaywrightPageAdapter(page)
    scraper = ScrapeRadicalAI()
    scraper._load_all_jobs(adapter)
    assert [job["title"] for job in scraper._extract_jobs(adapter)] == [
        "First", "Role 2", "Role 3",
    ]


@pytest.mark.parametrize("company_name", ["RadicalAI", "Model ML"])
def test_nodi_scraper_live(page, page_adapter, company_name):
    company = Companies.get_company(company_name)
    assert company in Companies.filter_companies(category="ai")
    assert company.scraper_type is ScrapeRadicalAI and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)
    print(json.dumps({"job_count": len(jobs), "jobs": jobs}, indent=2))

    count_text = page.get_by_text(re.compile(r"^\d+ Open Positions$")).inner_text()
    assert len(jobs) == int(count_text.split()[0])
    assert jobs
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company_name for job in jobs)
    assert all(job["title"].strip() for job in jobs)
    assert all(job["location"].strip() for job in jobs)
    assert len({job["link"] for job in jobs}) == len(jobs)
    assert all(
        job["link"].startswith("https://app.nodi.global/jobs/public/")
        for job in jobs
    )
