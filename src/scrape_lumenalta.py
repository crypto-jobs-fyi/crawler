from urllib.parse import quote, urljoin

from src.playwright_adapter import PlaywrightPageAdapter
from src.scrape_it import ScrapeIt


class ScrapeLumenalta(ScrapeIt):
    name = "LUMENALTA"

    def _extract_jobs(self, page: PlaywrightPageAdapter, web_page: str, company: str) -> list:
        jobs_data = page.execute_script(
            """
            const prefix = 'self.__next_f.push(';
            const chunks = Array.from(document.scripts, script => script.textContent.trim())
                .filter(text => text.startsWith(prefix))
                .map(text => JSON.parse(text.slice(prefix.length).replace(/\\);?\\s*$/, '')))
                .filter(chunk => chunk[0] === 1 && typeof chunk[1] === 'string')
                .map(chunk => chunk[1]).join('');
            const record = chunks.split('\\n').find(line => line.includes('"jobsData":'));
            if (!record) return null;

            const pending = [JSON.parse(record.slice(record.indexOf(':') + 1))];
            while (pending.length) {
                const item = pending.pop();
                if (!item || typeof item !== 'object') continue;
                if (Object.hasOwn(item, 'jobsData')) {
                    return {
                        clientJobs: item.jobsData?.clientJobs,
                        companyJobs: item.jobsData?.companyJobs,
                    };
                }
                pending.push(...Object.values(item));
            }
            return null;
            """
        )
        if not jobs_data or not all(
            isinstance(jobs_data.get(key), list) for key in ("clientJobs", "companyJobs")
        ):
            raise ValueError("Lumenalta job data is missing or invalid")

        jobs = []
        links = set()
        for role in jobs_data["clientJobs"] + jobs_data["companyJobs"]:
            title = role.get("name")
            slug = role.get("slug")
            if not isinstance(title, str) or not title.strip() or not isinstance(slug, str) or not slug.strip():
                raise ValueError(f"Incomplete Lumenalta job listing: {role}")
            link = urljoin(web_page, "/jobs/" + quote(slug.strip(), safe=""))
            if link in links:
                raise ValueError(f"Duplicate Lumenalta job link: {link}")
            links.add(link)
            jobs.append({
                "company": company,
                "title": title.strip(),
                "location": "Remote",
                "link": link,
            })
        return jobs

    def getJobs(self, page: PlaywrightPageAdapter, web_page: str, company: str) -> list:
        self.log_info("Scrape page", company=company, web_page=web_page)
        page.get(web_page)
        jobs = self._extract_jobs(page, web_page, company)
        self.log_info("Scrape summary", company=company, jobs_scraped=len(jobs))
        return jobs
