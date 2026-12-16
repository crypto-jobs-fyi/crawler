from src.playwright_adapter import PlaywrightPageAdapter, PlaywrightWait
from src.scrape_it import ScrapeIt


class ScrapePoint72(ScrapeIt):
    name = "POINT72"
    _role_selector = "#pagination2 #itemContainer > .thumbnail > li"

    def _listings_ready(self, page: PlaywrightPageAdapter) -> bool:
        return page.execute_script(
            """
            const count = document.querySelector('#cs-jobs-count-container')?.textContent
                .trim().match(/^(\\d+)\\s+Open Roles$/i);
            return count !== null && count !== undefined
                && Number(count[1]) === document.querySelectorAll(arguments[0]).length;
            """,
            self._role_selector,
        )

    def _extract_jobs(self, page: PlaywrightPageAdapter, company: str) -> list:
        roles = page.execute_script(
            """
            return Array.from(document.querySelectorAll(arguments[0]), role => {
                const link = role.querySelector('a.job-name');
                return {
                    title: link?.textContent.trim(),
                    location: Array.from(role.querySelectorAll('.job-location-place'),
                        place => place.textContent.trim()).filter(Boolean).join(' | '),
                    link: link?.getAttribute('href') ? link.href : null,
                };
            });
            """,
            self._role_selector,
        )
        jobs = []
        for role in roles:
            if not role.get("title") or not role.get("location") or not role.get("link"):
                raise ValueError(f"Incomplete Point72 job listing: {role}")
            jobs.append({"company": company, **role})
        return jobs

    def getJobs(self, page: PlaywrightPageAdapter, web_page: str, company: str) -> list:
        self.log_info("Scrape page", company=company, web_page=web_page)
        page.get(web_page)
        PlaywrightWait(page, 60).until(self._listings_ready)
        jobs = self._extract_jobs(page, company)
        self.log_info("Scrape summary", company=company, jobs_scraped=len(jobs))
        return jobs
