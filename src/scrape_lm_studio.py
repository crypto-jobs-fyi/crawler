from src.playwright_adapter import By, PlaywrightConditions, PlaywrightPageAdapter, PlaywrightWait
from src.scrape_it import ScrapeIt


class ScrapeLMStudio(ScrapeIt):
    name = "LM_STUDIO"
    _role_selector = 'section[aria-labelledby="open-roles-title"] > ul > li'

    def _extract_jobs(self, page: PlaywrightPageAdapter, company: str) -> list:
        roles = page.execute_script(
            """
            return Array.from(document.querySelectorAll(arguments[0]), role => {
                const link = role.querySelector('a[href]');
                const details = role.querySelectorAll('p > span:not([aria-hidden="true"])');
                return {
                    title: role.querySelector('h3')?.textContent.trim(),
                    location: details.length === 2 ? details[1].textContent.trim() : null,
                    link: link?.getAttribute('href')?.trim() ? link.href : null,
                };
            });
            """,
            self._role_selector,
        )
        jobs = []
        for role in roles:
            if not role.get("title") or not role.get("location") or not role.get("link"):
                raise ValueError(f"Incomplete LM Studio job listing: {role}")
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
