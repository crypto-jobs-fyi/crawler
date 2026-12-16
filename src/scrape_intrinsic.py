from src.playwright_adapter import By, PlaywrightConditions, PlaywrightPageAdapter, PlaywrightWait
from src.scrape_it import ScrapeIt


class ScrapeIntrinsic(ScrapeIt):
    name = "INTRINSIC"
    _role_selector = '[data-intr-gh="role-list"] > li:not([data-intr-gh="role-template"])'

    def _extract_jobs(self, page: PlaywrightPageAdapter, company: str) -> list:
        roles = page.execute_script(
            """
            return Array.from(document.querySelectorAll(arguments[0]), role => ({
                title: role.querySelector('[data-intr-gh="job-header"]')?.textContent.trim(),
                location: role.querySelector('[data-intr-gh="job-location"]')?.textContent.trim(),
                link: role.querySelector('[data-intr-gh="job-cta"]')?.href,
            }));
            """,
            self._role_selector,
        )
        jobs = []
        for role in roles:
            if not role.get("title") or not role.get("location") or not role.get("link"):
                raise ValueError(f"Incomplete Intrinsic job listing: {role}")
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
