from urllib.parse import urlsplit, urlunsplit

from src.playwright_adapter import By, PlaywrightConditions, PlaywrightPageAdapter, PlaywrightWait
from src.scrape_it import ScrapeIt


class ScrapeComeet(ScrapeIt):
    name = "COMEET"
    _iframe_selector = '#career-sec iframe[src*="comeet."]'
    _position_selector = "a.positionItem"

    def _extract_jobs(self, page: PlaywrightPageAdapter, company: str) -> list:
        roles = page.execute_script(
            """
            return Array.from(document.querySelectorAll(arguments[0]), role => ({
                title: role.querySelector('.positionTitle .positionLink')?.textContent.trim(),
                location: role.querySelector('.positionDetails li:has(.fa-map-marker)')?.textContent.trim(),
                link: role.getAttribute('href') ? role.href : null,
            }));
            """,
            self._position_selector,
        )
        jobs = []
        seen = set()
        for role in roles:
            if not role.get("title") or not role.get("location") or not role.get("link"):
                raise ValueError(f"Incomplete Comeet job listing: {role}")
            parts = urlsplit(role["link"])
            link = urlunsplit((parts.scheme, parts.netloc, parts.path, "", ""))
            if link in seen:
                raise ValueError(f"Duplicate Comeet job link: {link}")
            seen.add(link)
            jobs.append({
                "company": company,
                "title": role["title"],
                "location": role["location"],
                "link": link,
            })
        return jobs

    def getJobs(self, page: PlaywrightPageAdapter, web_page: str, company: str) -> list:
        self.log_info("Scrape page", company=company, web_page=web_page)
        page.get(web_page)
        iframe = PlaywrightWait(page, 30).until(
            PlaywrightConditions.presence_of_element_located((By.CSS_SELECTOR, self._iframe_selector))
        )
        page.switch_to.frame(iframe)
        try:
            PlaywrightWait(page, 60).until(
                PlaywrightConditions.presence_of_all_elements_located((By.CSS_SELECTOR, self._position_selector))
            )
            jobs = self._extract_jobs(page, company)
        finally:
            page.switch_to.default_content()
        self.log_info("Scrape summary", company=company, jobs_scraped=len(jobs))
        return jobs
