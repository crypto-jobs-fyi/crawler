from src.playwright_adapter import By, PlaywrightConditions, PlaywrightPageAdapter, PlaywrightWait
from src.scrape_it import ScrapeIt


class ScrapeTeamtailor(ScrapeIt):
    name = "TEAMTAILOR"
    _job_link_selector = 'li a[href*="/jobs/"]'

    def _extract_jobs(self, page: PlaywrightPageAdapter, company: str) -> list:
        job_data = page.execute_script(
            """
            return Array.from(document.querySelectorAll(arguments[0]), (link) => ({
                title: link.textContent.trim(),
                details: Array.from(link.nextElementSibling?.querySelectorAll(':scope > span') || [],
                    (span) => span.textContent.trim()).filter((text) => text && text !== '\\u00b7'),
                link: link.href,
            }));
            """,
            self._job_link_selector,
        )
        jobs = []
        for item in job_data:
            details = item["details"]
            if not item["title"] or not item["link"] or not details:
                raise ValueError(f"Incomplete Teamtailor job listing: {item}")
            if "remote" in details[-1].lower() and len(details) > 1:
                location = f"{details[-2]} · {details[-1]}"
            else:
                location = details[-1]
            jobs.append({
                "company": company,
                "title": item["title"],
                "location": location,
                "link": item["link"],
            })
        return jobs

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
