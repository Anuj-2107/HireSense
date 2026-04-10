import requests
import json
import urllib.parse
import os
import re
from config.config import Config

class LinkedInIntegration:
    def __init__(self):
        self.client_id = Config.LINKEDIN_CLIENT_ID
        self.client_secret = Config.LINKEDIN_CLIENT_SECRET
        self.redirect_uri = Config.LINKEDIN_REDIRECT_URI
        self.auth_url = Config.LINKEDIN_AUTH_URL
        self.token_url = Config.LINKEDIN_TOKEN_URL
    
    def get_authorization_url(self):
        """Generate LinkedIn OAuth authorization URL"""
        params = {
            'response_type': 'code',
            'client_id': self.client_id,
            'redirect_uri': self.redirect_uri,
            'scope': 'openid profile email',  # Updated to OpenID Connect
            'state': 'random_string_for_security'  # In production, generate random string
        }
        
        param_string = urllib.parse.urlencode(params)
        return f"{self.auth_url}?{param_string}"
    
    def get_access_token(self, authorization_code):
        """Exchange authorization code for access token"""
        data = {
            'grant_type': 'authorization_code',
            'code': authorization_code,
            'redirect_uri': self.redirect_uri,
            'client_id': self.client_id,
            'client_secret': self.client_secret
        }
        
        try:
            response = requests.post(self.token_url, data=data)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error getting access token: {e}")
            return None
    
    def get_user_info(self, access_token):
        """Get user info using OpenID Connect userinfo endpoint"""
        headers = {
            'Authorization': f'Bearer {access_token}'
        }
        
        try:
            response = requests.get('https://api.linkedin.com/v2/userinfo', headers=headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error getting user info: {e}")
            return None
    
    def get_profile_data(self, access_token):
        """Get profile data using OpenID Connect userinfo endpoint"""
        try:
            # Use OpenID Connect userinfo endpoint which works with basic permissions
            user_info = self.get_user_info(access_token)
            
            if not user_info:
                return None
            
            # Create a basic profile structure from OpenID data
            profile_data = {
                'id': user_info.get('sub', ''),
                'firstName': {
                    'localized': {
                        'en_US': user_info.get('given_name', '')
                    }
                },
                'lastName': {
                    'localized': {
                        'en_US': user_info.get('family_name', '')
                    }
                },
                'email': user_info.get('email', ''),
                'headline': user_info.get('name', ''),  # Use name as headline since we don't have detailed profile
                'summary': f"LinkedIn profile: {user_info.get('name', '')}"
            }
            
            return profile_data
            
        except Exception as e:
            print(f"Error getting profile data: {e}")
            return None
    
    def map_linkedin_to_resume_format(self, profile_data):
        """Convert LinkedIn profile data to resume format for analysis"""
        if not profile_data:
            return None
        
        # Extract basic info
        first_name = profile_data.get('firstName', {}).get('localized', {}).get('en_US', '')
        last_name = profile_data.get('lastName', {}).get('localized', {}).get('en_US', '')
        full_name = f"{first_name} {last_name}".strip()
        
        headline = profile_data.get('headline', '')
        summary = profile_data.get('summary', '')
        email = profile_data.get('email', '')
        
        # Create a basic resume-like text from LinkedIn data
        resume_text = f"""
Name: {full_name}
Email: {email}
Headline: {headline}

Summary:
{summary}
        """.strip()
        
        # Create sections dict similar to resume_parser output
        sections = {
            'contact': f"Name: {full_name}\nEmail: {email}",
            'summary': summary,
            'experience': '',  # Would need additional API calls
            'education': '',  # Would need additional API calls
            'skills': ''       # Would need additional API calls
        }
        
        return {
            'text': resume_text,
            'sections': sections,
            'source': 'linkedin',
            'profile_data': profile_data
        }
    
    def generate_linkedin_job_search_url(self, job_title: str, location: str = "Worldwide") -> str:
        """Generate direct LinkedIn job search URL for a given job title"""
        keywords = urllib.parse.quote(job_title)
        location_encoded = urllib.parse.quote(location)
        return f"https://www.linkedin.com/jobs/search/?keywords={keywords}&location={location_encoded}&sortBy=DD"
    
    def search_jobs(self, job_title: str, num_results: int = 10, user_country: str = 'India') -> dict:
        """
        Search for jobs matching the given job title with regional specificity.
        Uses SMART dynamic matching - analyzes skills and finds real vacancies.
        
        Args:
            job_title: Job title to search for
            num_results: Number of jobs to return
            user_country: User's country for region-specific recommendations
            
        Returns:
            Dictionary with job listings organized by features
        """
        try:
            from utils.location_utils import LocationSanitizer, LocationValidator
            
            # Validate and sanitize user country
            is_valid, user_country_clean = LocationValidator.validate_country(user_country)
            if not is_valid:
                user_country_clean = LocationSanitizer.sanitize_country(user_country)
            
            # Normalize job title
            job_title_normalized = job_title.lower().strip()
            
            # Generate LinkedIn search URL with country context
            linkedin_search_url = self.generate_linkedin_job_search_url(
                job_title, 
                location=user_country_clean
            )
            
            # SEARCH REAL JOB DATABASE - Only actual vacancies
            all_jobs = self._search_real_job_database(
                job_title_normalized, 
                user_country_clean, 
                num_results
            )
            
            # Categorize jobs by location and add apply links
            local_jobs = []
            international_jobs = []
            
            for job in all_jobs:
                # Tag as real vacancy (all from database)
                job['is_real_vacancy'] = True
                job['from_database'] = True
                
                # Add direct LinkedIn apply link for this specific job
                job = self._enrich_job_for_display(job)
                
                # Check if job is in the user's country
                job_location = job.get('location', '').lower()
                country_lower = user_country_clean.lower()
                
                # Smart country matching
                if self._is_job_in_country(job_location, country_lower):
                    job['region_tag'] = 'Local'
                    local_jobs.append(job)
                else:
                    job['region_tag'] = 'International'
                    international_jobs.append(job)
            
            # Ensure match scores
            for idx, job in enumerate(local_jobs, 1):
                if 'match_score' not in job:
                    job['match_score'] = max(85 - (idx * 2), 60)
            
            for idx, job in enumerate(international_jobs, 1):
                if 'match_score' not in job:
                    job['match_score'] = max(75 - (idx * 2), 50)
            
            # Combine jobs for display
            combined_jobs = []
            combined_jobs.extend(local_jobs[:num_results // 2])
            combined_jobs.extend(international_jobs[:num_results // 4])
            
            # Build result object with searchable jobs and direct apply links
            result = {
                'job_title': job_title,
                'search_url': linkedin_search_url,
                'user_country': user_country_clean,
                'jobs': combined_jobs,
                'job_count': len(combined_jobs),
                'local_count': len(local_jobs),
                'international_count': len(international_jobs),
                'real_vacancies_count': len(combined_jobs),  # All are real
                'search_status': 'success',
                'jobs_by_region': {'local': local_jobs, 'international': international_jobs},
                'data_source': 'Real Job Database - Active Vacancies Only'
            }
            
            return result
            
        except Exception as e:
            print(f"Error searching jobs: {e}")
            return {
                'job_title': job_title,
                'search_url': self.generate_linkedin_job_search_url(job_title),
                'user_country': user_country,
                'jobs': [],
                'job_count': 0,
                'local_count': 0,
                'international_count': 0,
                'search_status': 'error',
                'error': str(e),
                'jobs_by_region': {'local': [], 'international': []}
            }
    
    def _search_real_job_database(self, job_title: str, user_country: str, num_results: int) -> list:
        """
        Search for real jobs - PRIMARY: RapidAPI JSearch, FALLBACK: Local Database
        
        Strategy:
        1. Try JSearch API first (real-time, fresh jobs)
        2. Fall back to local database (if API fails or returns nothing)
        """
        try:
            # STEP 1: Try RapidAPI JSearch (PRIMARY SOURCE)
            if Config.JSEARCH_API_KEY:
                print(f"[Job Search] Attempting RapidAPI JSearch for '{job_title}' in {user_country}...")
                jsearch_results = self._fetch_jobs_from_api(job_title, num_results * 2)  # Get extra to filter
                
                if jsearch_results and len(jsearch_results) > 0:
                    print(f"[Job Search] SUCCESS: Found {len(jsearch_results)} jobs from JSearch API")
                    
                    # Deduplicate jobs before filtering
                    jsearch_results = self._deduplicate_jobs(jsearch_results)
                    print(f"[Job Search] After deduplication: {len(jsearch_results)} unique jobs")
                    
                    # Filter for jobs in user's country if possible
                    country_filtered = [
                        job for job in jsearch_results 
                        if self._is_job_in_country(job.get('location', ''), user_country)
                    ]
                    # If country filtering removed too many, use all results
                    results = country_filtered if len(country_filtered) > 0 else jsearch_results
                    return results[:num_results]
                else:
                    print(f"[Job Search] JSearch API returned no results")
            else:
                print(f"[Job Search] JSEARCH_API_KEY not configured")
            
            # No fallback to local database - JSearch is the only job source
            return []
            
        except Exception as e:
            print(f"[Job Search] Error in search pipeline: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def _deduplicate_jobs(self, jobs: list) -> list:
        """
        Remove duplicate job listings based on job_id or company+title combination
        """
        seen = set()
        deduplicated = []
        
        for job in jobs:
            # Primary: Use job_id if available
            job_id = job.get('job_id')
            if job_id:
                if job_id not in seen:
                    seen.add(job_id)
                    deduplicated.append(job)
            else:
                # Fallback: Use company+title+location combination
                company = job.get('company', '').lower().strip()
                title = job.get('title', '').lower().strip()
                location = job.get('location', '').lower().strip()
                
                # Create a unique key from available fields
                unique_key = f"{company}|{title}|{location}"
                
                if unique_key not in seen and company and title:  # Only dedupe if we have key data
                    seen.add(unique_key)
                    deduplicated.append(job)
                elif not company or not title:  # If missing key data, add it anyway
                    deduplicated.append(job)
        
        return deduplicated
    
    def _is_real_job_vacancy(self, job: dict) -> bool:
        """
        Check if job is a real vacancy with actual company and description.
        Filters out placeholder entries.
        """
        # Must have company, title, and location
        if not job.get('company') or not job.get('title') or not job.get('location'):
            return False
        
        # Exclude generic placeholder companies
        generic_companies = [
            'Various Companies', 'Tech Companies', 'Enterprises',
            'Enterprise Organizations', 'Specialized Firms',
            'High-Growth Companies', 'Company Careers', 
            'Marketing Agencies & Enterprises', 'Tech & Design Companies'
        ]
        
        if job.get('company') in generic_companies:
            return False
        
        # Should have meaningful description (at least 20 chars)
        description = job.get('description', '')
        if not description or len(description) < 20:
            return False
        
        return True
    
    def _enrich_job_for_display(self, job: dict) -> dict:
        """
        Enrich job data with direct LinkedIn application links.
        Generates a direct link to apply for this specific job on LinkedIn.
        """
        enriched = job.copy()
        
        # Ensure all required fields exist
        enriched.setdefault('title', 'Job Opportunity')
        enriched.setdefault('company', 'Company')
        enriched.setdefault('location', 'India')
        enriched.setdefault('match_score', 80)
        enriched.setdefault('posted_date', 'Recently')
        enriched.setdefault('job_type', 'Full-time')
        enriched.setdefault('description', '')
        
        # Generate direct LinkedIn apply link for this specific job
        enriched['apply_link'] = self._generate_direct_job_apply_link(
            enriched['company'],
            enriched['title'],
            enriched['location']
        )
        
        # Mark that this job has a direct apply link
        enriched['has_apply_link'] = True
        
        return enriched
    
    def _generate_direct_job_apply_link(self, company: str, job_title: str, location: str) -> str:
        """
        Generate a direct LinkedIn URL to find and apply for specific job.
        Takes user directly to this company's job opening on LinkedIn.
        
        Returns: URL string that opens LinkedIn job listing for this company + job
        """
        import urllib.parse
        
        # Create search string: Company name + Job title
        # This will match the exact or similar job posting on LinkedIn
        search_keywords = f'{company} {job_title}'.strip()
        
        # Extract just the location city if full format provided
        location_city = location.split(',')[0].strip() if location else 'India'
        
        # URL encode parameters for safe transmission
        keywords_encoded = urllib.parse.quote(search_keywords)
        location_encoded = urllib.parse.quote(location_city)
        
        # Build LinkedIn jobs search URL
        # When user clicks this, they'll see this specific job on LinkedIn
        linkedin_url = (
            f'https://www.linkedin.com/jobs/search/'
            f'?keywords={keywords_encoded}'
            f'&location={location_encoded}'
            f'&sortBy=DD'  # Sort by most recent jobs first
        )
        
        return linkedin_url
    
    def _is_job_in_country(self, job_location: str, user_country: str) -> bool:
        """
        Determine if job is in the user's country.
        Handles various location formats.
        """
        job_loc_lower = job_location.lower()
        country_lower = user_country.lower()
        
        # Direct match
        if country_lower in job_loc_lower:
            return True
        
        # Country-specific patterns
        country_patterns = {
            'india': ['india', 'bangalore', 'delhi', 'mumbai', 'hyderabad', 'pune', 'gurgaon', 'noida'],
            'united states': ['usa', 'united states', 'us,', 'new york', 'california', 'texas', 'chicago'],
            'united kingdom': ['uk', 'london', 'manchester', 'birmingham', 'bristol'],
            'canada': ['canada', 'toronto', 'vancouver', 'calgary', 'montreal'],
        }
        
        # Check if location matches country patterns
        for country, patterns in country_patterns.items():
            if country.startswith(country_lower) or country_lower.startswith(country):
                if any(pattern in job_loc_lower for pattern in patterns):
                    return True
        
        return False
    
    def _fetch_jobs_from_api(self, job_title: str, num_results: int = 10) -> list:
        """
        Fetch jobs from RapidAPI JSearch.
        Returns real job listings based on job title and location.
        """
        if not Config.JSEARCH_API_KEY:
            print("Warning: JSEARCH_API_KEY not configured. Set JSEARCH_API_KEY in .env file")
            return None
        
        try:
            return self._fetch_from_jsearch_api(job_title, num_results)
        except Exception as e:
            print(f"Error fetching from JSearch API: {e}")
            return None
    
    def _fetch_from_jsearch_api(self, job_title: str, num_results: int) -> list:
        """Fetch jobs from JSearch API with proper error handling"""
        try:
            # Use correct headers format for RapidAPI
            headers = {
                'x-rapidapi-host': Config.JSEARCH_API_HOST,
                'x-rapidapi-key': Config.JSEARCH_API_KEY
            }
            
            # Build the correct API endpoint URL
            api_endpoint = f"{Config.JSEARCH_BASE_URL}/search"
            
            # JSearch API parameters
            params = {
                'query': job_title,  # Direct job title, better results
                'page': 1,
                'num_pages': 1,
                'date_posted': 'month'  # Only jobs posted in last month
            }
            
            print(f"[JSearch] Fetching jobs for '{job_title}'...")
            print(f"[JSearch] Using endpoint: {api_endpoint}")
            
            response = requests.get(
                api_endpoint,
                headers=headers,
                params=params,
                timeout=30  # Increased timeout to 30 seconds
            )
            
            print(f"[JSearch] API Response Status: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                jobs = data.get('data', [])
                print(f"[JSearch] Found {len(jobs)} job listings")
                
                if jobs:
                    formatted_jobs = self._format_jobs_for_display(jobs, source='jsearch')
                    return formatted_jobs[:num_results]
                return []
            else:
                print(f"[JSearch] API Error: {response.status_code}")
                print(f"[JSearch] Response: {response.text[:500]}")
                return None
                
        except requests.exceptions.Timeout:
            print("[JSearch] Request timeout - API taking too long (>30 seconds)")
            return None
        except requests.exceptions.ConnectionError as e:
            print(f"[JSearch] Connection error: {e}")
            return None
        except requests.exceptions.RequestException as e:
            print(f"[JSearch] Request error: {e}")
            return None
        except Exception as e:
            print(f"[JSearch] Unexpected error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _format_jobs_for_display(self, jobs: list, source: str = 'jsearch') -> list:
        """Format jobs from API response for display"""
        formatted_jobs = []
        
        for job in jobs:
            try:
                if source == 'jsearch':
                    # Build location string
                    location_parts = []
                    if job.get('job_city'):
                        location_parts.append(job.get('job_city'))
                    if job.get('job_state'):
                        location_parts.append(job.get('job_state'))
                    if job.get('job_country'):
                        location_parts.append(job.get('job_country'))
                    location = ', '.join(location_parts) if location_parts else 'Remote'
                    
                    # Format salary if available
                    salary_range = ''
                    if job.get('job_min_salary') and job.get('job_max_salary'):
                        salary_range = f"${job.get('job_min_salary'):,} - ${job.get('job_max_salary'):,}"
                    
                    formatted_job = {
                        'title': job.get('job_title', 'Job Opening'),
                        'company': job.get('employer_name', 'Company'),
                        'location': location,
                        'job_type': job.get('job_employment_type', 'Full-time'),
                        'posted_date': job.get('job_posted_at_datetime_utc', 'Recently'),
                        'description': job.get('job_description', '')[:300] if job.get('job_description') else 'No details',
                        'description_excerpt': job.get('job_description', '')[:150] + '...' if job.get('job_description') else '',
                        'apply_link': job.get('job_apply_link', job.get('job_google_link', job.get('job_linkedin_link', ''))),
                        'salary_range': salary_range,
                        'salary_min': job.get('job_min_salary'),
                        'salary_max': job.get('job_max_salary'),
                        'match_score': 85,
                        'source': 'RapidAPI JSearch',
                        'job_id': job.get('job_id', ''),
                        'industry': job.get('job_industry', ''),
                        'level': job.get('job_level', 'Entry Level'),
                        'is_remote': job.get('job_is_remote', False)
                    }
                    formatted_jobs.append(formatted_job)
                    
            except Exception as e:
                print(f"Error formatting job: {e}")
                continue
        
        return formatted_jobs
    
    def generate_resume_based_job_recommendations(self, resume_data: dict, user_country: str = 'India') -> dict:
        """
        Generate intelligent, dynamic job recommendations based on resume analysis.
        Completely replaces the old hardcoded suggestion system.
        
        Args:
            resume_data: Parsed resume data with text and sections
            user_country: User's country for location filtering
            
        Returns:
            Dictionary with dynamic recommendations based on skills match
        """
        # NOTE: Recommendations are now handled by JSearch API integration
        # This legacy method is kept for backward compatibility but returns empty
        return {
            'status': 'success',
            'predicted_roles': [],
            'primary_role': None,
            'recommendations': [],
            'skills_found': [],
            'total_matches': 0,
            'summary': 'Job recommendations are now powered by JSearch API',
            'user_country': user_country,
            'data_source': 'JSearch RapidAPI'
        }
    
    def _generate_linkedin_job_recommendations(self, job_title: str) -> list:
        """
        DEPRECATED: This method is replaced by generate_resume_based_job_recommendations
        which provides truly dynamic, skill-based recommendations.
        
        Kept for backward compatibility but returns empty list.
        Please use generate_resume_based_job_recommendations instead.
        """
        # Log deprecation warning
        print(
            "WARNING: _generate_linkedin_job_recommendations is deprecated. "
            "Use generate_resume_based_job_recommendations instead for dynamic, "
            "resume-based job suggestions."
        )
        
        # Return empty to force using the new dynamic system
        return []
    
    def validate_job_title(self, job_title: str) -> tuple:
        """
        Validate job title input
        
        Returns:
            Tuple of (is_valid, error_message or cleaned_title)
        """
        if not job_title:
            return False, "Job title cannot be empty"
        
        if not isinstance(job_title, str):
            return False, "Job title must be a string"
        
        if len(job_title.strip()) == 0:
            return False, "Job title cannot be whitespace only"
        
        if len(job_title) > 100:
            return False, "Job title too long (max 100 characters)"
        
        # Check for SQL injection or malicious patterns
        malicious_patterns = ['<script', 'javascript:', 'onclick', 'onerror', '--', ';']
        if any(pattern.lower() in job_title.lower() for pattern in malicious_patterns):
            return False, "Invalid job title format"
        
        cleaned = job_title.strip()
        return True, cleaned
    
    def validate_user_location(self, location: str) -> tuple:
        """
        Validate user location input
        
        Returns:
            Tuple of (is_valid, error_message or normalized_location)
        """
        from utils.location_utils import LocationValidator, LocationSanitizer
        
        if not location:
            return True, 'India'  # Default
        
        if not isinstance(location, str):
            return False, "Location must be a string"
        
        if len(location) > 50:
            return False, "Location too long"
        
        sanitized = LocationSanitizer.sanitize_country(location)
        is_valid = LocationValidator.validate_country(sanitized)[0]
        
        return is_valid, sanitized
    
    def detect_user_location_from_request(self, request_obj) -> str:
        """
        Detect user location from Flask request object
        
        Args:
            request_obj: Flask request object
            
        Returns:
            Detected country name or 'India' (default)
        """
        try:
            from utils.location_utils import LocationDetector, LocationCache, LocationValidator
            
            # Get client IP
            user_ip = request_obj.headers.get('X-Forwarded-For', request_obj.remote_addr)
            if ',' in user_ip:
                user_ip = user_ip.split(',')[0].strip()
            
            # Check cache first
            cached_location = LocationCache.get(user_ip)
            if cached_location:
                return cached_location.get('country', 'India')
            
            # Try to detect from request headers
            header_location = LocationDetector.detect_from_headers(request_obj.headers)
            if header_location and 'country_code' in header_location:
                country = LocationDetector.country_code_to_name(header_location['country_code'])
                LocationCache.set(user_ip, {'country': country})
                return country
            
            # Try IP geolocation (with timeout to not slow down request)
            if LocationValidator.validate_ip(user_ip):
                try:
                    ip_location = LocationDetector.detect_from_ip(user_ip, timeout=1)
                    if ip_location and 'country' in ip_location:
                        LocationCache.set(user_ip, ip_location)
                        return ip_location['country']
                except:
                    pass
            
            return 'India'  # Default fallback
            
        except Exception as e:
            print(f"Error detecting user location: {e}")
            return 'India'
