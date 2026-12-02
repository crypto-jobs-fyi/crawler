from src.playwright_adapter import By, PlaywrightConditions, PlaywrightPageAdapter, PlaywrightWait
from src.scrape_it import ScrapeIt


class ScrapeSpaceX(ScrapeIt):
    name = "SPACEX"
    _job_link_selector = "a.job-title-link"

    def _extract_jobs(self, page: PlaywrightPageAdapter, company: str) -> list:
        job_data = page.execute_script(
            """
            return Array.from(document.querySelectorAll(arguments[0]), (link) => ({
                title: link.textContent.trim(),
                location: link.parentElement.querySelector('.job-location')?.textContent.trim() || '',
                link: link.href,
            }));
            """,
            self._job_link_selector,
        )
        jobs_by_link = {}
        for item in job_data:
            if not all(item.values()):
                raise ValueError(f"Incomplete SpaceX job listing: {item}")
            jobs_by_link[item["link"]] = {"company": company, **item}
        return list(jobs_by_link.values())

    def getJobs(self, page: PlaywrightPageAdapter, web_page: str, company: str) -> list:
        self.log_info("Scrape page", company=company, web_page=web_page)
        page.get(web_page)
        PlaywrightWait(page, 30).until(
            PlaywrightConditions.presence_of_element_located(
                (By.CSS_SELECTOR, self._job_link_selector)
            )
        )
        jobs = self._extract_jobs(page, company)
        self.log_info("Scrape summary", company=company, jobs_scraped=len(jobs))
        return jobs
