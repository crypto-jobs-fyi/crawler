from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from src.playwright_adapter import By, PlaywrightConditions as EC
from src.playwright_adapter import PlaywrightPageAdapter, PlaywrightWait
from src.playwright_adapter import PlaywrightElement
from src.scrape_it import ScrapeIt


def clean_location(location: str) -> str:
    locations: list[str] = list(filter(None, ([x.strip() for x in location.split('•')])))
    if len(locations) < 2:
        return "Remote"
    result: str = locations[1]
    return result.strip().replace('United States', 'US').replace('United Kingdom', 'UK').replace('United Arab Emirates', 'UAE')


class ScrapeAshbyhq(ScrapeIt):
    name = 'ashbyhq'.upper()
    _job_locator = 'a:has(h3.ashby-job-posting-brief-title)'

    def getJobs(self, page: PlaywrightPageAdapter, web_page: str, company: str) -> list:
        self.log_info(
            "Scrape page",
            company=company,
            web_page=web_page,
        )
        page.implicitly_wait(7)
        page.get(web_page)
        ashby_iframe = next(
            (
                iframe
                for iframe in page.find_elements(By.TAG_NAME, 'iframe')
                if 'ashbyhq.com' in (iframe.get_attribute('src') or '')
            ),
            None,
        )
        if ashby_iframe is not None:
            self.log_info(
                "Ashby iframe detected",
                company=company,
                web_page=web_page,
            )
            page.switch_to.frame(ashby_iframe)
        group_elements: list[PlaywrightElement] = PlaywrightWait(page, 20).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, self._job_locator))
        )
        self.log_info(
            "Job elements found",
            company=company,
            web_page=web_page,
            element_count=len(group_elements),
        )
        job_location_locator: str = 'div[class*="details_"] p'
        result: list = []
        for elem in group_elements:
            try:
                link_elem: PlaywrightElement = elem
                job_name_elem: PlaywrightElement = elem.find_element(By.CSS_SELECTOR, 'h3')
                location_elem: PlaywrightElement = elem.find_element(By.CSS_SELECTOR, job_location_locator)
                job_url: str = link_elem.get_attribute('href') or ''
                job_name: str = job_name_elem.text
                location: str = location_elem.text
            except PlaywrightTimeoutError as exc:
                if not result:
                    raise
                self.log_warning(
                    "Ashby job extraction timed out; returning jobs collected so far",
                    company=company,
                    web_page=web_page,
                    jobs_found=len(group_elements),
                    jobs_scraped=len(result),
                    error=str(exc),
                )
                break
            cleaned_location: str = location.replace('\n', ', ')
            job: dict = {
                "company": company,
                "title": job_name,
                "location": clean_location(cleaned_location),
                "link": job_url
            }
            result.append(job)
        self.log_info(
            "Scrape summary",
            company=company,
            web_page=web_page,
            jobs_found=len(group_elements),
            jobs_scraped=len(result),
        )
        return result
