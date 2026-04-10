# app.py
import os, re, json, uuid, time
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.utils import secure_filename
from config.config import Config

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"pdf", "txt", "docx"}
SESSION_DATA_FOLDER = os.path.join(UPLOAD_FOLDER, ".session_data")

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY
app.config["UPLOAD_FOLDER"] = Config.UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = Config.MAX_CONTENT_LENGTH
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(SESSION_DATA_FOLDER, exist_ok=True)
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB internal check

# Performance caches
_word_cache = {}
_regex_cache = {}

def _get_regex(pattern: str, flags: int = 0):
    """Cache compiled regex patterns for performance."""
    key = (pattern, flags)
    if key not in _regex_cache:
        _regex_cache[key] = re.compile(pattern, flags)
    return _regex_cache[key]

def allowed_file(filename: str) -> bool:
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in ALLOWED_EXTENSIONS

def store_analysis_data(data: dict) -> str:
    """
    Store large analysis data in a file and return session ID.
    This avoids the browser cookie size limit (4KB).
    
    Args:
        data: Analysis result dictionary to store
        
    Returns:
        session_id: Unique identifier for the stored data
    """
    session_id = str(uuid.uuid4())
    session_file = os.path.join(SESSION_DATA_FOLDER, f"{session_id}.json")
    
    try:
        with open(session_file, 'w') as f:
            json.dump(data, f)
        app.logger.info(f"Session data stored with ID: {session_id}")
        return session_id
    except Exception as e:
        app.logger.error(f"Error storing session data: {str(e)}")
        raise

def retrieve_analysis_data(session_id: str) -> dict:
    """
    Retrieve analysis data from file using session ID.
    
    Args:
        session_id: Unique identifier for the stored data
        
    Returns:
        data: Analysis result dictionary, or None if not found
    """
    session_file = os.path.join(SESSION_DATA_FOLDER, f"{session_id}.json")
    
    if not os.path.exists(session_file):
        app.logger.warning(f"Session file not found: {session_id}")
        return None
    
    try:
        with open(session_file, 'r') as f:
            data = json.load(f)
        app.logger.info(f"Session data retrieved: {session_id}")
        return data
    except Exception as e:
        app.logger.error(f"Error retrieving session data: {str(e)}")
        return None

def cleanup_old_sessions(max_age_hours: int = 24):
    """
    Clean up session files older than max_age_hours.
    
    Args:
        max_age_hours: Maximum age of session files in hours
    """
    try:
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600
        
        for filename in os.listdir(SESSION_DATA_FOLDER):
            if filename.endswith('.json'):
                filepath = os.path.join(SESSION_DATA_FOLDER, filename)
                file_age = current_time - os.path.getmtime(filepath)
                
                if file_age > max_age_seconds:
                    os.remove(filepath)
                    app.logger.info(f"Cleaned up old session: {filename}")
    except Exception as e:
        app.logger.error(f"Error during session cleanup: {str(e)}")

def convert_to_python_types(obj):
    """
    Recursively convert numpy types to native Python types for JSON serialization.
    
    Args:
        obj: Object to convert (dict, list, or scalar)
        
    Returns:
        JSON-serializable object with all numpy types converted to Python natives
    """
    import numpy as np
    
    if isinstance(obj, dict):
        return {key: convert_to_python_types(value) for key, value in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [convert_to_python_types(item) for item in obj]
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, (np.bool_)):
        return bool(obj)
    else:
        return obj

def get_top_5_role_fits(all_role_scores: dict) -> list:
    """
    Extract top 5 job roles by score from all role scores.
    Sorts in descending order by score percentage.
    
    Args:
        all_role_scores: Dictionary of {role_name: score_percentage}
        
    Returns:
        List of tuples: [(role_name, score), ...] sorted by score descending
    """
    if not all_role_scores:
        return []
    
    # Sort by score (value) in descending order
    sorted_roles = sorted(
        all_role_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )
    
    # Return top 5
    return sorted_roles[:5]

def is_valid_resume(parsed_data: dict) -> tuple:
    """
    Professional resume validation using multiple criteria.
    Returns (is_valid, error_message)
    Relaxed validation to accept more resume formats.
    """
    import re
    
    # Check if parsed data exists
    if not parsed_data:
        return False, "Unable to parse document. Please ensure it's a valid resume file."
    
    # Check if text was extracted
    text = parsed_data.get("text", "").strip()
    if not text or len(text) < 50:  # Reduced from 100 to 50
        return False, "The uploaded document is too short. Please provide a valid resume."
    
    sections = parsed_data.get("sections", {})
    text_lower = text.lower()
    
    # === CRITERION 1: RESUME STRUCTURE (RELAXED) ===
    resume_sections = ['experience', 'education', 'skills']
    has_proper_sections = sum(
        1 for section in resume_sections 
        if sections.get(section, "").strip() and len(sections.get(section, "").strip()) > 10  # Reduced from 50
    )
    
    # Require at least 1 section (relaxed from 2)
    if has_proper_sections < 1:
        # Check if we have ANY content that looks resume-like
        has_any_content = any(sections.get(s, "").strip() for s in resume_sections)
        if not has_any_content:
            return False, "Please upload a resume with your experience, education, or skills information."
    
    # === CRITERION 2: DATE PATTERN DETECTION (RELAXED) ===
    date_patterns = [
        r'\d{1,2}/\d{4}',  # MM/YYYY
        r'\d{1,2}/\d{1,2}/\d{4}',  # MM/DD/YYYY
        r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{4}',  # Month Year
        r'\d{4}\s*-\s*\d{4}',  # Year-Year
        r'(present|current|ongoing)',  # Current employment indicator
    ]
    date_matches = sum(
        len(re.findall(pattern, text_lower, re.IGNORECASE)) 
        for pattern in date_patterns
    )
    
    # Relaxed: Require only 1 date match instead of 3
    
    # === CRITERION 3: JOB TITLE DETECTION (EXPANDED) ===
    job_titles = [
        'engineer', 'developer', 'manager', 'analyst', 'architect', 'specialist',
        'director', 'lead', 'senior', 'junior', 'associate', 'coordinator',
        'administrator', 'designer', 'consultant', 'officer', 'executive',
        'programmer', 'data scientist', 'product', 'business', 'sales',
        'marketing', 'finance', 'accountant', 'researcher', 'instructor',
        'teacher', 'supervisor', 'intern', 'technician', 'operator',
        'student', 'fresher', 'graduate', 'trainee', 'assistant'  # Added entry-level
    ]
    job_title_count = sum(
        len(re.findall(rf'\b{title}\b', text_lower, re.IGNORECASE))
        for title in job_titles
    )
    
    # Relaxed: Require only 1 job title instead of 2
    
    # === CRITERION 4: RESUME KEYWORDS FREQUENCY (RELAXED) ===
    resume_keywords = {
        'experience': 1, 'employment': 1, 'work history': 1,
        'education': 1, 'degree': 1, 'university': 1, 'college': 1, 'school': 1,
        'skills': 1, 'expertise': 1, 'competency': 1, 'proficiency': 1,
        'certification': 1, 'certified': 1, 'project': 1, 'projects': 1,
        'summary': 1, 'objective': 1, 'professional': 1, 'responsible': 1,
    }
    
    keyword_score = 0
    for keyword, weight in resume_keywords.items():
        matches = len(re.findall(rf'\b{re.escape(keyword)}\b', text_lower, re.IGNORECASE))
        keyword_score += matches * weight
    
    # Relaxed: Require only 2 keyword points instead of 8
    
    # === CRITERION 5: EDUCATION/DEGREE DETECTION ===
    education_patterns = [
        r'\b(bachelor|master|phd|b\.?s\.?|m\.?s\.?|m\.?a\.?|b\.?a\.?|m\.?b\.?a\.?|b\.?tech|b\.?e\.?)',
        r'\b(university|college|institute|school|academy)',
    ]
    education_matches = sum(
        len(re.findall(pattern, text_lower, re.IGNORECASE))
        for pattern in education_patterns
    )
    
    # === CRITERION 6: COMPANY/ORGANIZATION NAME DETECTION ===
    company_date_pattern = r'[A-Z][A-Za-z\s&,\.]{2,30}(?:\d{1,2}/\d{4}|\d{4}-\d{4}|present)'
    company_matches = len(re.findall(company_date_pattern, text))
    
    # === FINAL SCORING (RELAXED) ===
    resume_confidence = {
        'has_proper_sections': 20 if has_proper_sections >= 1 else 0,  # 1 section instead of 2
        'has_dates': 20 if date_matches >= 1 else 0,  # 1 date instead of 3
        'has_job_titles': 20 if job_title_count >= 1 else 0,  # 1 title instead of 2
        'has_keywords': 20 if keyword_score >= 2 else 0,  # 2 points instead of 8
        'has_education': 10 if education_matches >= 0 else 0,  # 0 matches required
        'has_companies': 10 if company_matches >= 0 else 0,  # 0 matches required
    }
    
    total_score = sum(resume_confidence.values())
    
    # Require only 40% confidence (much more lenient than 70%)
    if total_score < 40:
        return False, f"This doesn't appear to be a professional resume. Please ensure it contains your work experience, education, or skills."
    
    return True, ""

def segment_word(word: str) -> str:
    """Segment concatenated words - fast heuristic without expensive spell checker."""
    if len(word) <= 2 or ' ' in word:
        return word
    
    if word != word.lower():
        return word
    
    # Check cache first
    if word in _word_cache:
        return _word_cache[word]
    
    # Only segment if word is very long (>18 chars)
    if len(word) <= 18:
        _word_cache[word] = word
        return word
    
    # Try common word boundaries for long words
    result = word
    for common_word in ['and', 'with', 'for', 'in', 'to', 'by', 'about', 'building']:
        pattern = rf'([a-z]){common_word}([a-z])'
        result = re.sub(pattern, rf'\1 {common_word} \2', result, flags=re.IGNORECASE)
    
    _word_cache[word] = result
    return result

def segment_words(text: str) -> str:
    """Segment concatenated words using fast heuristics."""
    words = text.split()
    segmented = [segment_word(w) if len(w) > 18 else w for w in words]
    return ' '.join(segmented)

def clean_text_format(text: str) -> str:
    """Clean and format text properly - optimized for speed."""
    if not text or len(text) < 5:
        return text
    
    # Use cached regex patterns to avoid recompilation
    text = _get_regex(r'\b(AI|ML|NLP|CV|API|REST|HTTP|JSON|CSS|HTML|JS|TS|SQL|DB|AWS|GCP|VR|AR|IoT|UI|UX)([a-z])', re.IGNORECASE).sub(r'\1 \2', text)
    text = _get_regex(r'([a-z])([A-Z])').sub(r'\1 \2', text)
    text = _get_regex(r'\s+').sub(' ', text)
    text = _get_regex(r'\s+([,.!?])').sub(r'\1', text)
    text = _get_regex(r'([,.!?])([a-zA-Z])').sub(r'\1 \2', text)
    text = _get_regex(r'\.{2,}').sub('.', text)
    
    return text.strip()

def summarize_text(parsed_data: dict, max_sentences: int = 5) -> dict:
    """Extracts resume details."""
    sections = parsed_data.get("sections", {})
    text = parsed_data.get("text", "")
    
    summary_data = {
        "experience_details": [],
        "education_details": [],
        "key_skills": [],
        "certifications": []
    }
    
    # Extract Experience Details
    summary_data["experience_details"] = extract_experience_details(sections)
    
    # Extract Education Details
    summary_data["education_details"] = extract_education_details(sections)
    
    # Extract Key Skills
    summary_data["key_skills"] = extract_key_skills(sections)
    
    # Extract Certifications
    summary_data["certifications"] = extract_certifications(sections)

    return summary_data


def extract_experience_details(sections: dict) -> list:
    """Extracts experience as bullet points."""
    details = []
    
    if sections.get("experience"):
        exp_text = sections["experience"]
        lines = [line.strip() for line in exp_text.split('\n') if line.strip()]
        
        # Filter meaningful lines - reasonable length and not all caps/numbers
        meaningful_lines = [
            line for line in lines 
            if 20 <= len(line) <= 200 and not line.isupper() and not line.isdigit()
        ]
        
        # Take up to 5 experience details
        for line in meaningful_lines[:5]:
            # Use cached regex patterns for cleanup
            clean_line = _get_regex(r'^\d+\.\s*').sub('', line)
            clean_line = _get_regex(r'^[•\*\-]\s*').sub('', clean_line)
            clean_line = _get_regex(r'\s+').sub(' ', clean_line)
            clean_line = clean_line.strip()
            clean_line = clean_line[:100] + "..." if len(clean_line) > 100 else clean_line
            if clean_line and len(clean_line) > 15:
                details.append(clean_line)
    
    return details

def extract_education_details(sections: dict) -> list:
    """Extracts educational background as bullet points."""
    details = []
    
    if sections.get("education"):
        edu_text = sections["education"]
        lines = [line.strip() for line in edu_text.split('\n') if line.strip()]
        
        # Filter meaningful lines - reasonable length, not all caps/numbers
        meaningful_lines = [
            line for line in lines 
            if 15 <= len(line) <= 150 and not line.isupper() and not line.isdigit()
        ]
        
        # Take up to 4 education details
        for line in meaningful_lines[:4]:
            clean_line = _get_regex(r'^\d+\.\s*').sub('', line)
            clean_line = _get_regex(r'^[•\*\-]\s*').sub('', clean_line)
            clean_line = _get_regex(r'\s+').sub(' ', clean_line)
            clean_line = clean_line.strip()
            clean_line = clean_line[:100] + "..." if len(clean_line) > 100 else clean_line
            if clean_line and len(clean_line) > 12:
                details.append(clean_line)
    
    return details

def extract_certifications(sections: dict) -> list:
    """Extracts certifications and licenses."""
    certs = []
    
    # Check for dedicated certifications section
    for key in ['certifications', 'certificates', 'licenses', 'awards']:
        if sections.get(key) and sections[key].strip():
            cert_text = sections[key]
            lines = [line.strip() for line in cert_text.split('\n') if line.strip()]
            meaningful_lines = [
                line for line in lines 
                if 8 <= len(line) <= 150 and not line.isupper() and not line.isdigit()
            ]
            for line in meaningful_lines[:4]:
                clean_line = _get_regex(r'^\d+\.\s*').sub('', line)
                clean_line = _get_regex(r'^[•\*\-]\s*').sub('', clean_line)
                clean_line = _get_regex(r'\s+').sub(' ', clean_line)
                clean_line = clean_line.strip()
                clean_line = clean_line[:95] + "..." if len(clean_line) > 95 else clean_line
                if clean_line and len(clean_line) > 7:
                    certs.append(clean_line)
            break
    
    return certs

def extract_key_skills(sections: dict) -> list:
    """Extracts and cleans key skills from the resume with multiple fallback strategies."""
    skills_set = set()
    
    # Primary: Extract from dedicated skills section
    if sections.get("skills") and sections["skills"].strip():
        skills_text = sections["skills"]
        # Handle multiple delimiters using cached regex
        raw_skills = _get_regex(r'[,;|•\-~\n]').split(skills_text)
        for skill in raw_skills:
            clean_skill = skill.strip()
            clean_skill = _get_regex(r'\s*\(.*?\)').sub('', clean_skill)
            clean_skill = _get_regex(r'\s*-\s*.*$').sub('', clean_skill)
            clean_skill = clean_skill.strip()
            if clean_skill and 3 <= len(clean_skill) <= 60:
                skills_set.add(clean_skill)
    
    # Secondary: Extract technical keywords from experience section
    if sections.get("experience") and sections["experience"].strip():
        exp_text = sections["experience"].lower()
        tech_keywords = ['python', 'java', 'javascript', 'sql', 'html', 'css', 'react', 'node',
                        'aws', 'azure', 'docker', 'kubernetes', 'git', 'linux', 'windows',
                        'machine learning', 'deep learning', 'data analysis', 'statistics',
                        'flask', 'django', 'spring', 'mongodb', 'postgresql', 'mysql',
                        'rest api', 'graphql', 'microservices', 'agile', 'scrum',
                        'c++', 'c#', '.net', 'golang', 'rust', 'ruby', 'php', 'scala',
                        'hadoop', 'spark', 'tableau', 'power bi', 'excel', 'vba',
                        'tensorflow', 'pytorch', 'scikit-learn', 'numpy', 'pandas']
        
        for keyword in tech_keywords:
            pattern = r'\b' + re.escape(keyword) + r'\b'
            if _get_regex(pattern).search(exp_text):
                if keyword.isupper():
                    skills_set.add(keyword.upper())
                elif keyword in ['aws', 'git', 'sql']:
                    skills_set.add(keyword.upper())
                else:
                    skills_set.add(keyword.title())
    
    
    # Remove duplicates and common words
    common_words = {'and', 'or', 'the', 'a', 'an', 'in', 'of', 'for', 'to', 'with'}
    skills_set = {skill for skill in skills_set if skill.lower() not in common_words}
    
    # Sort and return top skills
    skills_list = sorted(list(skills_set))
    return skills_list[:12]  # Return up to 12 skills

# LinkedIn Integration Routes
@app.route("/linkedin/login")
def linkedin_login():
    """Redirect to LinkedIn OAuth login"""
    from integrations.linkedin_integration import LinkedInIntegration
    linkedin = LinkedInIntegration()
    auth_url = linkedin.get_authorization_url()
    return redirect(auth_url)

@app.route("/linkedin/callback")
def linkedin_callback():
    """Handle LinkedIn OAuth callback"""
    from integrations.linkedin_integration import LinkedInIntegration
    
    # Get authorization code from LinkedIn
    authorization_code = request.args.get('code')
    if not authorization_code:
        flash("LinkedIn authorization failed")
        return redirect(url_for("index"))
    
    try:
        # Exchange code for access token
        linkedin = LinkedInIntegration()
        token_data = linkedin.get_access_token(authorization_code)
        
        if not token_data or 'access_token' not in token_data:
            flash("Failed to get LinkedIn access token")
            return redirect(url_for("index"))
        
        access_token = token_data['access_token']
        
        # Get user profile data
        profile_data = linkedin.get_profile_data(access_token)
        
        if not profile_data:
            flash("Failed to fetch LinkedIn profile")
            return redirect(url_for("index"))
        
        # Convert LinkedIn data to resume format
        resume_data = linkedin.map_linkedin_to_resume_format(profile_data)
        
        if not resume_data:
            flash("Failed to process LinkedIn profile")
            return redirect(url_for("index"))
        
        # Store LinkedIn data in session for processing
        session['linkedin_data'] = resume_data
        
        # Process the LinkedIn profile through existing analysis
        return process_linkedin_profile(resume_data)
        
    except Exception as e:
        app.logger.exception("Error during LinkedIn OAuth callback")
        flash("An error occurred while processing your LinkedIn profile")
        return redirect(url_for("index"))

def process_linkedin_profile(resume_data):
    """Process LinkedIn profile through existing analysis pipeline with JSearch integration"""
    try:
        from core.feedback_engine import analyze_resume, predict_best_job_role
        from integrations.linkedin_integration import LinkedInIntegration
        from integrations.jsearch_integration import JSearchIntegration
        
        resume_text = resume_data.get("text", "")
        
        # Predict the best job role based on matched skills
        prediction_result = predict_best_job_role(resume_text)
        selected_role = prediction_result["predicted_role"]
        role_prediction_confidence = prediction_result["confidence"]
        all_role_scores = prediction_result["all_scores"]
        
        # Analyze resume with the predicted role
        result = analyze_resume(resume_data, selected_role)
        summary = summarize_text(resume_data, max_sentences=5)
        
        # Detect user location and search for jobs
        linkedin = LinkedInIntegration()
        user_location = linkedin.detect_user_location_from_request(request)
        
        # Map user location to country code for JSearch
        country_code = "us"  # Default
        if user_location:
            location_mapping = {
                "india": "in", "uk": "gb", "canada": "ca", "australia": "au",
                "germany": "de", "france": "fr", "singapore": "sg", "uae": "ae"
            }
            country_code = location_mapping.get(user_location.lower(), "us")
        
        # USE JSEARCH API TO SEARCH FOR JOBS
        jsearch = JSearchIntegration()
        
        # Build search query with role and location
        search_query = f"{selected_role} jobs"
        if user_location:
            search_query = f"{selected_role} jobs in {user_location}"
        
        # Initialize job search results with default empty state
        job_search_results = None
        salary_estimate = None
        formatted_jobs = []
        
        try:
            # Search for jobs using JSearch API
            job_search_results = jsearch.search_jobs(
                query=search_query,
                page=1,
                num_pages=2,  # Get 2 pages = ~20 jobs
                country=country_code,
                date_posted="month"  # Recent jobs from last month
            )
            
            # Log the response for debugging
            app.logger.info(f"JSearch API Response Status: {job_search_results.get('status')}")
            
            # Get salary estimate for the predicted role
            # DISABLED: Commenting out to reduce API quota consumption
            # if job_search_results.get('status') == 'success' and user_location:
            #     salary_result = jsearch.get_salary_estimate(
            #         job_title=selected_role,
            #         location=user_location
            #     )
            #     if salary_result.get('status') == 'success':
            #         salary_estimate = salary_result.get('salary_info')
            
            # Format job results with LinkedIn integration
            if job_search_results.get('status') == 'success':
                # Deduplicate jobs first
                jobs_list = job_search_results.get('jobs', [])
                seen_job_ids = set()
                seen_job_combos = set()
                
                for job in jobs_list:
                    # Check for duplicates by job_id
                    job_id = job.get('job_id')
                    if job_id and job_id in seen_job_ids:
                        continue
                    if job_id:
                        seen_job_ids.add(job_id)
                    
                    # Check for duplicates by title+company+location combo
                    job_title_dedup = job.get('job_title', '').lower().strip()
                    employer = job.get('employer_name', '').lower().strip()
                    location = job.get('job_location', '').lower().strip()
                    combo_key = f"{job_title_dedup}|{employer}|{location}"
                    
                    if combo_key in seen_job_combos:
                        continue
                    if job_title_dedup and employer:
                        seen_job_combos.add(combo_key)
                    
                    formatted_job = {
                        'job_id': job.get('job_id'),
                        'job_title': job.get('job_title'),
                        'employer_name': job.get('employer_name'),
                        'employer_logo': job.get('employer_logo'),
                        'job_location': job.get('job_location'),
                        'job_country': job.get('job_country'),
                        'job_employment_type': job.get('job_employment_type'),
                        'job_salary': None,
                        'job_description': job.get('job_description', '')[:300] if job.get('job_description') else '',
                        'job_required_skills': job.get('job_required_skills', []),
                        'apply_link': None,
                        'apply_via_linkedin': True
                    }
                    
                    # Add salary if available
                    if job.get('job_min_salary') and job.get('job_max_salary'):
                        currency = job.get('job_salary_currency', 'USD')
                        period = job.get('job_salary_period', 'YEAR')
                        formatted_job['job_salary'] = {
                            'min': job.get('job_min_salary'),
                            'max': job.get('job_max_salary'),
                            'currency': currency,
                            'period': period
                        }
                    
                    # Get apply link from apply_options
                    apply_options = job.get('apply_options', [])
                    if apply_options and len(apply_options) > 0:
                        formatted_job['apply_link'] = apply_options[0].get('apply_link')
                        formatted_job['apply_via_linkedin'] = 'linkedin' in apply_options[0].get('publisher', '').lower()
                    
                    formatted_jobs.append(formatted_job)
                
                app.logger.info(f"Successfully retrieved {len(formatted_jobs)} jobs from JSearch API")
            else:
                app.logger.warning(f"JSearch API returned non-success status: {job_search_results.get('status')}, Message: {job_search_results.get('message')}")
        
        except Exception as e:
            app.logger.exception(f"Error while calling JSearch API: {str(e)}")
            job_search_results = {
                'status': 'error',
                'message': f'Failed to fetch job listings: {str(e)}'
            }
        
        # Ensure job_search_results_final is always properly initialized
        if job_search_results is None:
            job_search_results_final = {
                'status': 'error',
                'jobs': [],
                'job_count': 0,
                'data_source': 'JSearch RapidAPI',
                'search_query': search_query,
                'error_message': 'Failed to fetch job data'
            }
        else:
            job_search_results_final = {
                'status': job_search_results.get('status', 'error'),
                'jobs': formatted_jobs,
                'job_count': len(formatted_jobs),
                'data_source': 'JSearch RapidAPI',
                'search_query': search_query,
                'error_message': job_search_results.get('message') if job_search_results.get('status') != 'success' else None,
                'salary_estimate': salary_estimate
            }
        
        # Get top 5 role fits for display
        top_5_roles = get_top_5_role_fits(all_role_scores)
        
        # Store analysis results in session for multi-page access
        # Convert numpy types to Python types for JSON serialization
        analysis_result = convert_to_python_types({
            'score': result.get("score", 0),
            'coverage': result.get("coverage", 0),
            'confidence': result.get("confidence", 0),
            'relevance_score': result.get("relevance_score", 0),
            'suggestions': result.get("suggestions", [])[:3],  # Limit to top 3
            'hr_questions': result.get("hr_questions"),
            'tech_questions': result.get("tech_questions"),
            'missing_skills': result.get("skill_gap", {}).get("missing_skills", [])[:5],  # Limit to 5
            'matched_skills': result.get("skill_gap", {}).get("matched_skills", [])[:5],  # Limit to 5
            'selected_role': selected_role,
            'predicted_role': selected_role,
            'role_prediction_confidence': role_prediction_confidence,
            'all_role_scores': all_role_scores,
            'top_5_roles': top_5_roles,
            'job_search_results': job_search_results_final,
            'user_location': user_location,
            'source': 'LinkedIn'
        })
        
        # Store analysis result in file instead of session to avoid cookie size limit
        session_id = store_analysis_data(analysis_result)
        session['session_id'] = session_id
        
        return redirect(url_for("result"))
        
    except Exception as e:
        app.logger.exception("Error processing LinkedIn profile")
        flash("There was an error processing your LinkedIn profile")
        return redirect(url_for("index"))

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/result")
def result():
    """Render results page from session data"""
    session_id = session.get('session_id')
    if not session_id:
        app.logger.warning("Attempt to access /result without session ID")
        flash("No analysis data found. Please upload a resume first.")
        return redirect(url_for("index"))
    
    result_data = retrieve_analysis_data(session_id)
    if not result_data:
        app.logger.warning(f"Attempt to access /result with invalid session ID: {session_id}")
        flash("No analysis data found. Please upload a resume first.")
        return redirect(url_for("index"))
    
    app.logger.info("Rendering /result with session data")
    return render_template(
        "result.html",
        score=result_data.get("score", 0),
        coverage=result_data.get("coverage", 0),
        confidence=result_data.get("confidence", 0),
        relevance_score=result_data.get("relevance_score", 0),
        suggestions=result_data.get("suggestions", []),
        hr_questions=result_data.get("hr_questions"),
        tech_questions=result_data.get("tech_questions"),
        missing_skills=result_data.get("missing_skills", []),
        matched_skills=result_data.get("matched_skills", []),
        evidence={},  # Not stored in session to save space
        selected_role=result_data.get("selected_role"),
        predicted_role=result_data.get("predicted_role"),
        role_prediction_confidence=result_data.get("role_prediction_confidence"),
        all_role_scores=result_data.get("all_role_scores", {}),
        top_5_roles=result_data.get("top_5_roles", []),
        resume_text="",  # Not stored in session to save space
        summary_data={},  # Not stored in session to save space
        job_market={},  # Not stored in session to save space
        strengths_weaknesses={},  # Not stored in session to save space
        job_search_results=result_data.get("job_search_results", {}),
        user_location=result_data.get("user_location"),
        salary_estimate=None  # Not stored in session to save space
    )

@app.route("/interview")
def interview():
    """Render interview preparation page from session data"""
    session_id = session.get('session_id')
    if not session_id:
        flash("No interview data found. Please upload a resume first.")
        return redirect(url_for("index"))
    
    result_data = retrieve_analysis_data(session_id)
    if not result_data:
        flash("No interview data found. Please upload a resume first.")
        return redirect(url_for("index"))
    
    return render_template(
        "interview.html",
        hr_questions=result_data.get("hr_questions", []),
        tech_questions=result_data.get("tech_questions", []),
        selected_role=result_data.get("selected_role", "Professional"),
        predicted_role=result_data.get("predicted_role", "Professional")
    )

@app.route("/linkedin")
def linkedin_jobs():
    """Render job listings page from session data"""
    session_id = session.get('session_id')
    if not session_id:
        flash("No job data found. Please upload a resume first.")
        return redirect(url_for("index"))
    
    result_data = retrieve_analysis_data(session_id)
    if not result_data:
        flash("No job data found. Please upload a resume first.")
        return redirect(url_for("index"))
    
    job_search_results = result_data.get("job_search_results", {})
    
    return render_template(
        "linkedin.html",
        job_search_results=job_search_results,
        selected_role=result_data.get("selected_role", "Job"),
        user_location=result_data.get("user_location", "Global")
    )

@app.route("/upload", methods=["POST"])
def upload():
    # validate file present
    if "resume" not in request.files:
        flash("No file part in the request")
        app.logger.error("No file part in request")
        return redirect(url_for("index"))

    file = request.files["resume"]

    if file.filename == "":
        flash("No file selected")
        app.logger.error("No filename provided")
        return redirect(url_for("index"))

    # Check file size
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)
    if size > MAX_FILE_SIZE:
        flash("File is too large (max 5MB)")
        return redirect(url_for("index"))

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        saved_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(saved_path)
        app.logger.info(f"File saved: {filename}")

        try:
            from core.feedback_engine import analyze_resume, predict_best_job_role
            from core.resume_parser import parse_resume
            from integrations.linkedin_integration import LinkedInIntegration
            from integrations.jsearch_integration import JSearchIntegration
            
            app.logger.info(f"Starting resume parsing for: {filename}")
            parsed = parse_resume(saved_path)
            app.logger.info(f"Resume parsed successfully")
            
            # Validate if the document is actually a resume
            is_valid, error_message = is_valid_resume(parsed)
            if not is_valid:
                app.logger.error(f"Invalid resume: {error_message}")
                flash(f"Invalid Resume: {error_message}")
                return redirect(url_for("index"))
            
            resume_text = parsed.get("text", "")
            
            # Predict the best job role based on matched skills
            prediction_result = predict_best_job_role(resume_text)
            selected_role = prediction_result["predicted_role"]
            role_prediction_confidence = prediction_result["confidence"]
            all_role_scores = prediction_result["all_scores"]
            
            # Get top 5 role fits for display
            top_5_roles = get_top_5_role_fits(all_role_scores)
            
            # Analyze resume with the predicted role
            result = analyze_resume(parsed, selected_role)
            summary = summarize_text(parsed, max_sentences=5)
            
            # Detect user location for job searching
            linkedin = LinkedInIntegration()
            user_location = linkedin.detect_user_location_from_request(request)
            
            # Map user location to country code for JSearch
            country_code = "us"  # Default
            if user_location:
                location_mapping = {
                    "india": "in", "uk": "gb", "canada": "ca", "australia": "au",
                    "germany": "de", "france": "fr", "singapore": "sg", "uae": "ae"
                }
                country_code = location_mapping.get(user_location.lower(), "us")
            
            # USE JSEARCH API TO SEARCH FOR JOBS
            jsearch = JSearchIntegration()
            
            # Build search query with role and location
            search_query = f"{selected_role} jobs"
            if user_location:
                search_query = f"{selected_role} jobs in {user_location}"
            
            # Initialize job search results with default empty state
            job_search_results = None
            salary_estimate = None
            formatted_jobs = []
            
            try:
                # Search for jobs using JSearch API
                job_search_results = jsearch.search_jobs(
                    query=search_query,
                    page=1,
                    num_pages=2,  # Get 2 pages = ~20 jobs
                    country=country_code,
                    date_posted="month"  # Recent jobs from last month
                )
                
                # Log the response for debugging
                app.logger.info(f"JSearch API Response Status: {job_search_results.get('status')}")
                
                # Get salary estimate for the predicted role
                # DISABLED: Commenting out to reduce API quota consumption
                # if job_search_results.get('status') == 'success' and user_location:
                #     salary_result = jsearch.get_salary_estimate(
                #         job_title=selected_role,
                #         location=user_location
                #     )
                #     if salary_result.get('status') == 'success':
                #         salary_estimate = salary_result.get('salary_info')
                
                # Format job results with LinkedIn integration
                if job_search_results.get('status') == 'success':
                    # Deduplicate jobs first
                    jobs_list = job_search_results.get('jobs', [])
                    seen_job_ids = set()
                    seen_job_combos = set()
                    
                    for job in jobs_list:
                        # Check for duplicates by job_id
                        job_id = job.get('job_id')
                        if job_id and job_id in seen_job_ids:
                            continue
                        if job_id:
                            seen_job_ids.add(job_id)
                        
                        # Check for duplicates by title+company+location combo
                        job_title_dedup = job.get('job_title', '').lower().strip()
                        employer = job.get('employer_name', '').lower().strip()
                        location = job.get('job_location', '').lower().strip()
                        combo_key = f"{job_title_dedup}|{employer}|{location}"
                        
                        if combo_key in seen_job_combos:
                            continue
                        if job_title_dedup and employer:
                            seen_job_combos.add(combo_key)
                        
                        formatted_job = {
                            'job_id': job.get('job_id'),
                            'job_title': job.get('job_title'),
                            'employer_name': job.get('employer_name'),
                            'employer_logo': job.get('employer_logo'),
                            'job_location': job.get('job_location'),
                            'job_country': job.get('job_country'),
                            'job_employment_type': job.get('job_employment_type'),
                            'job_salary': None,
                            'job_description': job.get('job_description', '')[:300] if job.get('job_description') else '',
                            'job_required_skills': job.get('job_required_skills', []),
                            'apply_link': None,
                            'apply_via_linkedin': True
                        }
                        
                        # Add salary if available
                        if job.get('job_min_salary') and job.get('job_max_salary'):
                            currency = job.get('job_salary_currency', 'USD')
                            period = job.get('job_salary_period', 'YEAR')
                            formatted_job['job_salary'] = {
                                'min': job.get('job_min_salary'),
                                'max': job.get('job_max_salary'),
                                'currency': currency,
                                'period': period
                            }
                        
                        # Get apply link from apply_options
                        apply_options = job.get('apply_options', [])
                        if apply_options and len(apply_options) > 0:
                            formatted_job['apply_link'] = apply_options[0].get('apply_link')
                            formatted_job['apply_via_linkedin'] = 'linkedin' in apply_options[0].get('publisher', '').lower()
                        
                        formatted_jobs.append(formatted_job)
                    
                    app.logger.info(f"Successfully retrieved {len(formatted_jobs)} jobs from JSearch API")
                else:
                    app.logger.warning(f"JSearch API returned non-success status: {job_search_results.get('status')}, Message: {job_search_results.get('message')}")
            
            except Exception as e:
                app.logger.exception(f"Error while calling JSearch API: {str(e)}")
                job_search_results = {
                    'status': 'error',
                    'message': f'Failed to fetch job listings: {str(e)}'
                }
            
            # Ensure job_search_results_final is always properly initialized
            if job_search_results is None:
                job_search_results_final = {
                    'status': 'error',
                    'jobs': [],
                    'job_count': 0,
                    'data_source': 'JSearch RapidAPI',
                    'search_query': search_query,
                    'error_message': 'Failed to fetch job data'
                }
            else:
                job_search_results_final = {
                    'status': job_search_results.get('status', 'error'),
                    'jobs': formatted_jobs,
                    'job_count': len(formatted_jobs),
                    'data_source': 'JSearch RapidAPI',
                    'search_query': search_query,
                    'error_message': job_search_results.get('message') if job_search_results.get('status') != 'success' else None,
                    'salary_estimate': salary_estimate
                }
            
        except Exception as e:
            app.logger.exception(f"Error while parsing or analyzing resume: {str(e)}")
            flash("There was an error processing the resume. Ensure the file is a real PDF/DOCX/TXT.")
            return redirect(url_for("index"))

        # Store analysis results in session for multi-page access
        # Convert numpy types to Python types for JSON serialization
        app.logger.info("Converting analysis results to Python types...")
        analysis_result = convert_to_python_types({
            'score': result.get("score", 0),
            'coverage': result.get("coverage", 0),
            'confidence': result.get("confidence", 0),
            'relevance_score': result.get("relevance_score", 0),
            'suggestions': result.get("suggestions", [])[:3],  # Limit to top 3
            'hr_questions': result.get("hr_questions"),
            'tech_questions': result.get("tech_questions"),
            'missing_skills': result.get("skill_gap", {}).get("missing_skills", [])[:5],  # Limit to 5
            'matched_skills': result.get("skill_gap", {}).get("matched_skills", [])[:5],  # Limit to 5
            'selected_role': selected_role,
            'predicted_role': selected_role,
            'role_prediction_confidence': role_prediction_confidence,
            'all_role_scores': all_role_scores,
            'top_5_roles': top_5_roles,
            'job_search_results': job_search_results_final,
            'user_location': user_location,
        })
        app.logger.info("Analysis result converted successfully")
        
        # Store analysis result in file instead of session to avoid cookie size limit
        session_id = store_analysis_data(analysis_result)
        session['session_id'] = session_id
        app.logger.info(f"Session ID: {session_id} stored in cookie (minimal size)")
        app.logger.info("Session data stored successfully, redirecting to /result")

        return redirect(url_for("result"))
    else:
        flash("Allowed file types are: pdf, txt, docx")
        return redirect(url_for("index"))

@app.route("/load_more_jobs", methods=["GET"])
def load_more_jobs():
    """Load additional job listings for a specific role and country"""
    from integrations.jsearch_integration import JSearchIntegration
    import json
    
    try:
        job_title = request.args.get("role", "software engineer").lower()
        country = request.args.get("country", "India")
        page = request.args.get("page", 3, type=int)  # Load next page
        
        # Search for jobs using JSearch API
        jsearch = JSearchIntegration()
        job_search_results = jsearch.search_jobs(
            query=f"{job_title} jobs in {country}",
            page=page,
            num_pages=1,
            date_posted="month"
        )
        
        if job_search_results.get('status') == 'success':
            jobs = job_search_results.get('jobs', [])
            return json.dumps({
                'success': True,
                'jobs': jobs,
                'country': country,
                'role': job_title,
                'count': len(jobs)
            }), 200, {'Content-Type': 'application/json'}
        else:
            return json.dumps({
                'success': False,
                'error': 'No more jobs found',
                'jobs': []
            }), 200, {'Content-Type': 'application/json'}
        
    except Exception as e:
        app.logger.exception("Error loading more jobs")
        return json.dumps({
            'success': False,
            'error': str(e)
        }), 500, {'Content-Type': 'application/json'}

if __name__ == "__main__":
    # Disable the reloader (use_reloader=False) to prevent the server from restarting 
    # when it detects file changes in site-packages or the uploads folder.
    # This specifically fixes the ERR_UPLOAD_FILE_CHANGED error on Windows.
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
