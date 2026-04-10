"""
JSearch API Integration Module
Handles all interactions with the JSearch RapidAPI endpoints for:
- Job Search
- Job Details
- Salary Estimation (General and Company-specific)
"""

import requests
import logging
from typing import Dict, List, Optional, Tuple
from config.config import Config

logger = logging.getLogger(__name__)


class JSearchIntegration:
    """
    Integrates with JSearch RapidAPI for job search, details, and salary information.
    """

    def __init__(self):
        """Initialize JSearch API with credentials."""
        self.api_key = Config.JSEARCH_API_KEY
        self.api_host = Config.JSEARCH_API_HOST
        self.base_url = "https://jsearch.p.rapidapi.com"
        self.headers = {
            "x-rapidapi-host": self.api_host,
            "x-rapidapi-key": self.api_key,
        }

        if not self.api_key or self.api_key == 'YOUR_JSEARCH_API_KEY_HERE':
            logger.warning("JSearch API key is not configured. Job search functionality will be unavailable. Please set JSEARCH_API_KEY in .env file. Get your key from: https://rapidapi.com/laimoon-laimoon/api/jsearch")
        elif len(self.api_key) < 20:
            logger.warning(f"JSearch API key appears to be invalid (length: {len(self.api_key)}). Please verify JSEARCH_API_KEY is correct.")

    def search_jobs(
        self,
        query: str,
        page: int = 1,
        num_pages: int = 1,
        country: str = "us",
        language: str = None,
        date_posted: str = "all",
        work_from_home: bool = False,
        employment_types: str = None,
        job_requirements: str = None,
        radius: int = None,
    ) -> Dict:
        """
        Search for jobs using JSearch API.

        Args:
            query: Free-form job search query (e.g., "developer jobs in chicago")
            page: Page number (1-50, default: 1)
            num_pages: Number of pages to return (1-50, default: 1)
            country: ISO 3166-1 alpha-2 country code (default: "us")
            language: ISO 639 language code (optional)
            date_posted: Filter by posting date (all, today, 3days, week, month)
            work_from_home: Only return remote jobs (default: False)
            employment_types: Comma-separated (FULLTIME, CONTRACTOR, PARTTIME, INTERN)
            job_requirements: Comma-separated requirements
            radius: Distance in km from query location

        Returns:
            Dictionary with search results and status
        """
        try:
            endpoint = f"{self.base_url}/search"

            params = {
                "query": query,
                "page": page,
                "num_pages": num_pages,
                "country": country,
                "date_posted": date_posted,
                "work_from_home": "true" if work_from_home else "false",
            }

            # Add optional parameters if provided
            if language:
                params["language"] = language
            if employment_types:
                params["employment_types"] = employment_types
            if job_requirements:
                params["job_requirements"] = job_requirements
            if radius:
                params["radius"] = radius

            response = requests.get(
                endpoint, headers=self.headers, params=params, timeout=30
            )
            response.raise_for_status()

            data = response.json()

            if data.get("status") == "OK":
                jobs = data.get("data", [])
                
                # Clean and standardize job data
                processed_jobs = []
                for job in jobs:
                    processed_jobs.append(self._process_job_listing(job))

                return {
                    "status": "success",
                    "query": query,
                    "country": country,
                    "page": page,
                    "num_pages": num_pages,
                    "total_jobs": len(jobs),
                    "jobs": processed_jobs,
                    "request_id": data.get("request_id"),
                }
            else:
                return {
                    "status": "error",
                    "message": "JSearch API returned non-OK status",
                    "api_status": data.get("status"),
                }

        except requests.exceptions.Timeout:
            logger.error("JSearch API request timed out")
            return {"status": "error", "message": "Request timed out"}
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Connection error to JSearch API: {str(e)}")
            return {"status": "error", "message": "Connection error"}
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error from JSearch API: {str(e)}")
            status_code = response.status_code if 'response' in locals() else 'Unknown'
            
            # Handle rate limiting (429)
            if status_code == 429:
                return {
                    "status": "error",
                    "message": "API rate limit exceeded. Your RapidAPI quota has been used up. Please upgrade your plan at https://rapidapi.com/laimoon-laimoon/api/jsearch or wait for your quota to reset.",
                }
            
            return {
                "status": "error",
                "message": f"HTTP error: {status_code}",
            }
        except Exception as e:
            logger.error(f"Unexpected error in search_jobs: {str(e)}")
            return {"status": "error", "message": f"Unexpected error: {str(e)}"}

    def get_job_details(
        self, job_ids: List[str], country: str = "us", language: str = None
    ) -> Dict:
        """
        Get details for one or more jobs by ID.
        Supports batching up to 20 IDs.

        Args:
            job_ids: List of job IDs to retrieve (up to 20)
            country: ISO 3166-1 alpha-2 country code (default: "us")
            language: ISO 639 language code (optional)

        Returns:
            Dictionary with job details
        """
        try:
            if not job_ids:
                return {"status": "error", "message": "No job IDs provided"}

            # Limit to 20 IDs for batch operation
            if len(job_ids) > 20:
                logger.warning(f"Limiting job IDs to 20 (provided: {len(job_ids)})")
                job_ids = job_ids[:20]

            endpoint = f"{self.base_url}/job-details"

            params = {
                "job_id": ",".join(job_ids),
                "country": country,
            }

            if language:
                params["language"] = language

            response = requests.get(
                endpoint, headers=self.headers, params=params, timeout=30
            )
            response.raise_for_status()

            data = response.json()

            if data.get("status") == "OK":
                job_details = data.get("data", [])
                
                processed_details = []
                for detail in job_details:
                    processed_details.append(self._process_job_detail(detail))

                return {
                    "status": "success",
                    "total_jobs": len(job_details),
                    "jobs": processed_details,
                    "request_id": data.get("request_id"),
                }
            else:
                return {
                    "status": "error",
                    "message": "JSearch API returned non-OK status",
                    "api_status": data.get("status"),
                }

        except requests.exceptions.Timeout:
            logger.error("JSearch API request timed out")
            return {"status": "error", "message": "Request timed out"}
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error from JSearch API: {str(e)}")
            status_code = response.status_code if 'response' in locals() else 'Unknown'
            
            # Handle rate limiting (429)
            if status_code == 429:
                return {
                    "status": "error",
                    "message": "API rate limit exceeded. Your RapidAPI quota has been used up. Please upgrade your plan at https://rapidapi.com/laimoon-laimoon/api/jsearch or wait for your quota to reset.",
                }
            
            return {
                "status": "error",
                "message": f"HTTP error: {status_code}",
            }
        except Exception as e:
            logger.error(f"Unexpected error in get_job_details: {str(e)}")
            return {"status": "error", "message": f"Unexpected error: {str(e)}"}

    def get_salary_estimate(
        self,
        job_title: str,
        location: str,
        location_type: str = "ANY",
        years_of_experience: str = "ALL",
    ) -> Dict:
        """
        Get general salary estimation for a job title and location.

        Args:
            job_title: Job title (e.g., "nodejs developer")
            location: Free-text location (e.g., "new york")
            location_type: ANY, CITY, STATE, COUNTRY (default: "ANY")
            years_of_experience: ALL, LESS_THAN_ONE, ONE_TO_THREE, FOUR_TO_SIX,
                                SEVEN_TO_NINE, TEN_TO_FOURTEEN, ABOVE_FIFTEEN

        Returns:
            Dictionary with salary estimation data
        """
        try:
            if not job_title or not location:
                return {
                    "status": "error",
                    "message": "Job title and location are required",
                }

            endpoint = f"{self.base_url}/estimated-salary"

            params = {
                "job_title": job_title,
                "location": location,
                "location_type": location_type,
                "years_of_experience": years_of_experience,
            }

            response = requests.get(
                endpoint, headers=self.headers, params=params, timeout=30
            )
            response.raise_for_status()

            data = response.json()

            if data.get("status") == "OK":
                salary_data = data.get("data", [])

                if salary_data:
                    return {
                        "status": "success",
                        "job_title": job_title,
                        "location": location,
                        "salary_info": self._process_salary_data(salary_data[0]),
                        "request_id": data.get("request_id"),
                    }
                else:
                    return {
                        "status": "no_data",
                        "message": "No salary data found for this job title and location",
                    }
            else:
                return {
                    "status": "error",
                    "message": "JSearch API returned non-OK status",
                    "api_status": data.get("status"),
                }

        except requests.exceptions.Timeout:
            logger.error("JSearch API request timed out")
            return {"status": "error", "message": "Request timed out"}
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error from JSearch API: {str(e)}")
            status_code = response.status_code if 'response' in locals() else 'Unknown'
            
            # Handle rate limiting (429)
            if status_code == 429:
                return {
                    "status": "error",
                    "message": "API rate limit exceeded. Your RapidAPI quota has been used up. Please upgrade your plan at https://rapidapi.com/laimoon-laimoon/api/jsearch or wait for your quota to reset.",
                }
            
            return {
                "status": "error",
                "message": f"HTTP error: {status_code}",
            }
        except Exception as e:
            logger.error(f"Unexpected error in get_salary_estimate: {str(e)}")
            return {"status": "error", "message": f"Unexpected error: {str(e)}"}

    def get_company_salary(
        self,
        company: str,
        job_title: str,
        location: str = None,
        location_type: str = "ANY",
        years_of_experience: str = "ALL",
    ) -> Dict:
        """
        Get company-specific salary estimation.

        Args:
            company: Company name (e.g., "Amazon")
            job_title: Job title (e.g., "software developer")
            location: Free-text location (optional)
            location_type: ANY, CITY, STATE, COUNTRY (default: "ANY")
            years_of_experience: Experience level

        Returns:
            Dictionary with company-specific salary data
        """
        try:
            if not company or not job_title:
                return {
                    "status": "error",
                    "message": "Company and job title are required",
                }

            endpoint = f"{self.base_url}/estimated-salary"

            params = {
                "company": company,
                "job_title": job_title,
                "location_type": location_type,
                "years_of_experience": years_of_experience,
            }

            if location:
                params["location"] = location

            response = requests.get(
                endpoint, headers=self.headers, params=params, timeout=30
            )
            response.raise_for_status()

            data = response.json()

            if data.get("status") == "OK":
                salary_data = data.get("data", [])

                if salary_data:
                    return {
                        "status": "success",
                        "company": company,
                        "job_title": job_title,
                        "location": location or "Not specified",
                        "salary_info": self._process_salary_data(salary_data[0]),
                        "request_id": data.get("request_id"),
                    }
                else:
                    return {
                        "status": "no_data",
                        "message": f"No salary data found for {job_title} at {company}",
                    }
            else:
                return {
                    "status": "error",
                    "message": "JSearch API returned non-OK status",
                    "api_status": data.get("status"),
                }

        except requests.exceptions.Timeout:
            logger.error("JSearch API request timed out")
            return {"status": "error", "message": "Request timed out"}
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error from JSearch API: {str(e)}")
            status_code = response.status_code if 'response' in locals() else 'Unknown'
            
            # Handle rate limiting (429)
            if status_code == 429:
                return {
                    "status": "error",
                    "message": "API rate limit exceeded. Your RapidAPI quota has been used up. Please upgrade your plan at https://rapidapi.com/laimoon-laimoon/api/jsearch or wait for your quota to reset.",
                }
            
            return {
                "status": "error",
                "message": f"HTTP error: {status_code}",
            }
        except Exception as e:
            logger.error(f"Unexpected error in get_company_salary: {str(e)}")
            return {"status": "error", "message": f"Unexpected error: {str(e)}"}

    # Helper methods
    def _process_job_listing(self, job: Dict) -> Dict:
        """Process and clean job listing data."""
        return {
            "job_id": job.get("job_id"),
            "job_title": job.get("job_title"),
            "employer_name": job.get("employer_name"),
            "employer_logo": job.get("employer_logo"),
            "job_description": job.get("job_description"),
            "job_highlight": job.get("job_highlight"),
            "job_location": job.get("job_location"),
            "job_country": job.get("job_country"),
            "job_employment_type": job.get("job_employment_type"),
            "job_min_salary": job.get("job_min_salary"),
            "job_max_salary": job.get("job_max_salary"),
            "job_salary_currency": job.get("job_salary_currency"),
            "job_salary_period": job.get("job_salary_period"),
            "job_posted_at_timestamp": job.get("job_posted_at_timestamp"),
            "job_posted_at_datetime_utc": job.get("job_posted_at_datetime_utc"),
            "job_is_you_apply": job.get("job_is_you_apply"),
            "apply_options": job.get("apply_options"),
            "job_required_experience": job.get("job_required_experience"),
            "job_required_skills": job.get("job_required_skills"),
        }

    def _process_job_detail(self, detail: Dict) -> Dict:
        """Process and clean job detail data."""
        return {
            "job_id": detail.get("job_id"),
            "job_title": detail.get("job_title"),
            "employer_name": detail.get("employer_name"),
            "employer_logo": detail.get("employer_logo"),
            "employer_website": detail.get("employer_website"),
            "employer_company_type": detail.get("employer_company_type"),
            "job_description": detail.get("job_description"),
            "job_location": detail.get("job_location"),
            "job_country": detail.get("job_country"),
            "job_employment_type": detail.get("job_employment_type"),
            "job_min_salary": detail.get("job_min_salary"),
            "job_max_salary": detail.get("job_max_salary"),
            "job_salary_currency": detail.get("job_salary_currency"),
            "job_salary_period": detail.get("job_salary_period"),
            "job_posted_at_datetime_utc": detail.get("job_posted_at_datetime_utc"),
            "job_required_experience": detail.get("job_required_experience"),
            "job_required_skills": detail.get("job_required_skills"),
            "job_highlights": detail.get("job_highlights"),
            "apply_options": detail.get("apply_options"),
        }

    def _process_salary_data(self, salary_info: Dict) -> Dict:
        """Process and clean salary estimation data."""
        return {
            "location": salary_info.get("location"),
            "job_title": salary_info.get("job_title"),
            "company": salary_info.get("company"),
            "min_salary": salary_info.get("min_salary"),
            "max_salary": salary_info.get("max_salary"),
            "median_salary": salary_info.get("median_salary"),
            "min_base_salary": salary_info.get("min_base_salary"),
            "max_base_salary": salary_info.get("max_base_salary"),
            "median_base_salary": salary_info.get("median_base_salary"),
            "min_additional_pay": salary_info.get("min_additional_pay"),
            "max_additional_pay": salary_info.get("max_additional_pay"),
            "median_additional_pay": salary_info.get("median_additional_pay"),
            "salary_period": salary_info.get("salary_period"),
            "salary_currency": salary_info.get("salary_currency"),
            "confidence": salary_info.get("confidence"),
            "salary_count": salary_info.get("salary_count"),
        }

    def format_salary_range(self, salary_info: Dict) -> str:
        """Format salary range for display."""
        if not salary_info:
            return "Salary not available"

        min_salary = salary_info.get("min_salary")
        max_salary = salary_info.get("max_salary")
        currency = salary_info.get("salary_currency", "USD")
        period = (salary_info.get("salary_period", "YEAR") or "YEAR").lower()

        if min_salary and max_salary:
            return f"${min_salary:,.0f} - ${max_salary:,.0f} {currency}/{period}"
        elif min_salary:
            return f"${min_salary:,.0f}+ {currency}/{period}"
        elif max_salary:
            return f"${max_salary:,.0f} {currency}/{period}"
        else:
            return "Salary not available"
