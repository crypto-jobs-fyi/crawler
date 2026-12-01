from urllib.parse import urljoin

from src.scrape_it import ScrapeIt


class ScrapeAyarLabs(ScrapeIt):
    name = 'AYAR_LABS'

    def getJobs(self, page, web_page, company) -> list:
        self.log_info(
            "Scrape page",
            company=company,
            web_page=web_page,
        )
        page.implicitly_wait(7)
        page.get(web_page)
        jobs = page.execute_script(
            "return window.__AYAR_CAREER_JOBS__ || null;"
        )
        if not isinstance(jobs, list):
            raise RuntimeError("Ayar Labs jobs data was not found on the careers page")

        result = []
        for job in jobs:
            job_id = job.get("id")
            if not job_id:
                raise RuntimeError("Ayar Labs job is missing its id")
            location = ", ".join(
                part
                for part in (job.get("city"), job.get("state"), job.get("country"))
                if part
            )
            result.append(
                {
                    "company": company,
                    "title": job.get("title", ""),
                    "location": location,
                    "link": urljoin(
                        web_page,
                        f"/careers/job/?jobID={job_id}&gnk=job&gni={job_id}",
                    ),
                }
            )
        self.log_info(
            "Scrape summary",
            company=company,
            web_page=web_page,
            jobs_found=len(jobs),
            jobs_scraped=len(result),
        )
        return result
