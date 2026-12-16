from urllib.parse import quote, urljoin

from src.playwright_adapter import PlaywrightPageAdapter
from src.scrape_it import ScrapeIt


class ScrapeHiBob(ScrapeIt):
    name = "HIBOB"

    def _extract_jobs(self, positions: list, company: str, web_page: str) -> list:
        jobs = []
        for position in positions:
            title = position.get("title")
            site = position.get("site")
            job_id = position.get("id")
            workplace = position.get("workspaceType")
            if (
                not isinstance(title, str) or not title.strip()
                or not isinstance(site, str) or not site.strip()
                or not isinstance(job_id, str) or not job_id.strip()
                or (workplace is not None and not isinstance(workplace, str))
            ):
                raise ValueError(f"Incomplete HiBob job listing: {position}")
            location = site.strip()
            if workplace and workplace.strip():
                location += f", {workplace.strip()}"
            jobs.append({
                "company": company,
                "title": title.strip(),
                "location": location,
                "link": urljoin(web_page, "/jobs/" + quote(job_id.strip(), safe="")),
            })
        return jobs

    def getJobs(self, page: PlaywrightPageAdapter, web_page: str, company: str) -> list:
        self.log_info("Scrape page", company=company, web_page=web_page)
        page.get(web_page)
        positions = page.execute_script(
            """
            return (async () => {
                const response = await fetch('/api/job-ad');
                if (!response.ok) throw new Error('HiBob request failed: ' + response.status);
                const payload = await response.json();
                return payload.jobAdDetails.map(({id, title, site, workspaceType}) =>
                    ({id, title, site, workspaceType}));
            })();
            """
        )
        jobs = self._extract_jobs(positions, company, web_page)
        self.log_info("Scrape summary", company=company, jobs_scraped=len(jobs))
        return jobs
