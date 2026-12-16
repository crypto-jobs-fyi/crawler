from src.playwright_adapter import By, PlaywrightConditions, PlaywrightPageAdapter, PlaywrightWait
from src.scrape_it import ScrapeIt


class ScrapeAtlassian(ScrapeIt):
    name = "ATLASSIAN"
    _role_selector = 'tr:has(a[data-event-container="careersGallery"][href*="/company/careers/details/"])'

    def _extract_jobs(self, page: PlaywrightPageAdapter, company: str) -> list:
        roles = page.execute_script(
            """
            return Array.from(document.querySelectorAll(arguments[0]), row => ({
                title: row.querySelector('a[data-event-container="careersGallery"]')?.textContent.trim(),
                location: row.querySelector('td:nth-child(2)')?.textContent.trim(),
                link: row.querySelector('a[data-event-container="careersGallery"]')?.href,
            }));
            """,
            self._role_selector,
        )
        jobs = []
        for role in roles:
            if not role.get("title") or role.get("location") is None or not role.get("link"):
                raise ValueError(f"Incomplete Atlassian job listing: {role}")
            jobs.append({"company": company, **role})
        return jobs

    def getJobs(self, page: PlaywrightPageAdapter, web_page: str, company: str) -> list:
        self.log_info("Scrape page", company=company, web_page=web_page)
        page.get(web_page)
        PlaywrightWait(page, 30).until(
            PlaywrightConditions.presence_of_all_elements_located((By.CSS_SELECTOR, self._role_selector))
        )
        jobs = self._extract_jobs(page, company)
        missing_locations = sum(not job["location"] for job in jobs)
        if missing_locations:
            self.log_warning(
                "Atlassian listings have no location",
                company=company,
                missing_locations=missing_locations,
            )
        self.log_info("Scrape summary", company=company, jobs_scraped=len(jobs))
        return jobs
