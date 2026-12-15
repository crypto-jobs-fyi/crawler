import pytest

from src.companies import Companies
from src.scrape_bamboohr import ScrapeBambooHR


def test_bamboohr_extracts_all_departments_and_trims_fields():
    payload = {"departments": [
        {"positions": [{
            "name": " Engineer ", "location": " Remote ",
            "url": "https://example.bamboohr.com/careers/1",
        }]},
        {"positions": [{
            "name": "Analyst", "location": "Mexico City",
            "url": "https://example.bamboohr.com/careers/2",
        }]},
    ]}
    jobs = ScrapeBambooHR()._extract_jobs(payload, "bitso")
    assert jobs == [
        {"company": "bitso", "title": "Engineer", "location": "Remote",
         "link": "https://example.bamboohr.com/careers/1"},
        {"company": "bitso", "title": "Analyst", "location": "Mexico City",
         "link": "https://example.bamboohr.com/careers/2"},
    ]
    assert ScrapeBambooHR()._extract_jobs({"departments": []}, "bitso") == []


def test_bamboohr_rejects_incomplete_listing():
    payload = {"departments": [{"positions": [
        {"name": "Engineer", "location": "", "url": "https://example.com/job"}
    ]}]}
    with pytest.raises(ValueError, match="Incomplete BambooHR job listing"):
        ScrapeBambooHR()._extract_jobs(payload, "bitso")


def test_bitso_bamboohr_live(page, page_adapter):
    company = Companies.get_company("bitso")
    assert company in Companies.filter_companies(category="crypto")
    assert company.scraper_type is ScrapeBambooHR and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    payload = page.evaluate("""async () => {
        const embed = document.getElementById('BambooHR');
        const response = await fetch(`https://${embed.dataset.domain}/jobs/embed2.php?version=${encodeURIComponent(embed.dataset.version)}&format=json`);
        if (!response.ok) throw new Error(`BambooHR request failed: ${response.status}`);
        return await response.json();
    }""")
    positions = [position for department in payload["departments"] for position in department["positions"]]
    assert jobs
    assert len(jobs) == len(positions)
    assert {job["link"]: (job["title"], job["location"]) for job in jobs} == {
        position["url"].strip(): (position["name"].strip(), position["location"].strip())
        for position in positions
    }
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)


def test_aras_bamboohr_live(page, page_adapter):
    company = Companies.get_company("Aras")
    assert company in Companies.filter_companies(category="tech")
    assert company.scraper_type is ScrapeBambooHR and company.headless
    jobs = company.scraper_type().getJobs(page_adapter, company.jobs_url, company.company_name)

    links = page.locator('a.job-listing__link').evaluate_all("(links) => links.map(link => link.href)")
    response = page.request.get("https://aras.bamboohr.com/jobs/embed2.php?version=1.0.0&format=json")
    assert response.ok
    payload = response.json()
    positions = [position for department in payload["departments"] for position in department["positions"]]
    assert jobs
    assert len(jobs) == len(positions)
    assert {job["link"]: (job["title"], job["location"]) for job in jobs} == {
        position["url"].strip(): (position["name"].strip(), position["location"].strip())
        for position in positions
    }
    assert links and all(link.startswith("https://aras.bamboohr.com/careers/") for link in links)
    assert all(set(job) == {"company", "title", "location", "link"} for job in jobs)
    assert all(job["company"] == company.company_name and all(job.values()) for job in jobs)
