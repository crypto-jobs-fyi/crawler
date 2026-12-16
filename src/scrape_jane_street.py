from src.playwright_adapter import By, PlaywrightConditions, PlaywrightPageAdapter, PlaywrightWait
from src.scrape_it import ScrapeIt


class ScrapeJaneStreet(ScrapeIt):
    name = "JANE_STREET"
    _role_selector = (
        ".experienced-candidates-display .jobs-container > "
        "a:has(> .experienced-candidates.job.open)"
    )

    def _extract_jobs(self, page: PlaywrightPageAdapter, company: str) -> list:
        roles = page.execute_script(
            """
            return Array.from(document.querySelectorAll(arguments[0]), role => ({
                title: role.querySelector('.position p')?.textContent.trim(),
                location: role.querySelector('.city p')?.textContent.trim(),
                link: role.href,
            }));
            """,
            self._role_selector,
        )
        jobs = []
        for role in roles:
            if not role.get("title") or not role.get("location") or not role.get("link"):
                raise ValueError(f"Incomplete Jane Street job listing: {role}")
            jobs.append({"company": company, **role})
        return jobs

    def getJobs(self, page: PlaywrightPageAdapter, web_page: str, company: str) -> list:
        self.log_info("Scrape page", company=company, web_page=web_page)
        page.get(web_page)
        PlaywrightWait(page, 30).until(
            PlaywrightConditions.presence_of_all_elements_located((By.CSS_SELECTOR, self._role_selector))
        )
        jobs = self._extract_jobs(page, company)
        self.log_info("Scrape summary", company=company, jobs_scraped=len(jobs))
        return jobs
