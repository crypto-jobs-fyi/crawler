from src.playwright_adapter import By, PlaywrightConditions, PlaywrightPageAdapter, PlaywrightWait
from src.scrape_it import ScrapeIt


class ScrapeBambooHR(ScrapeIt):
    name = "BAMBOOHR"

    def _extract_jobs(self, payload: dict, company: str) -> list:
        jobs = []
        for department in payload["departments"]:
            for position in department["positions"]:
                title = position["name"].strip()
                location = position["location"].strip()
                link = position["url"].strip()
                if not title or not location or not link.startswith(("https://", "http://")):
                    raise ValueError(f"Incomplete BambooHR job listing: {position}")
                jobs.append({
                    "company": company,
                    "title": title,
                    "location": location,
                    "link": link,
                })
        return jobs

    def getJobs(self, page: PlaywrightPageAdapter, web_page: str, company: str) -> list:
        self.log_info("Scrape page", company=company, web_page=web_page)
        page.get(web_page)
        PlaywrightWait(page, 30).until(
            PlaywrightConditions.presence_of_element_located((By.ID, "BambooHR"))
        )
        payload = page.execute_script(
            """
            return (async () => {
                const embed = document.getElementById('BambooHR');
                const domain = embed.getAttribute('data-domain') || '';
                if (!/^[a-z0-9-]+(?:\\.[a-z0-9-]+)*\\.bamboohr\\.com$/i.test(domain)) {
                    throw new Error('Invalid BambooHR domain: ' + domain);
                }
                const params = new URLSearchParams({
                    version: embed.getAttribute('data-version') || '1.0.0',
                    format: 'json'
                });
                const department = embed.getAttribute('data-departmentId');
                if (department) params.set('departmentId', department);
                const response = await fetch(`https://${domain}/jobs/embed2.php?${params}`);
                if (!response.ok) throw new Error('BambooHR request failed: ' + response.status);
                return await response.json();
            })();
            """
        )
        jobs = self._extract_jobs(payload, company)
        self.log_info("Scrape summary", company=company, jobs_scraped=len(jobs))
        return jobs
