# feedback_engine.py
import re
import numpy as np
from core.skill_database import JOB_ROLES, SKILL_ONTOLOGY
from core.question_generator import generate_hr_questions, generate_technical_questions

# Caches for performance
_model = None
_pattern_cache = None
_skill_extraction_cache = {}

# Skill demand mapping: defines high-demand skills by role for salary/market analysis
SKILL_DEMAND_MAP = {
    "Data Scientist": {
        "high_demand": ["Python", "Machine Learning", "SQL", "Statistics", "Pandas", "NumPy"],
        "moderate_demand": ["Data Visualization", "Scikit-learn", "Data Cleaning", "Excel", "Tableau"],
        "salary_range": (90000, 180000)
    },
    "Full Stack Developer": {
        "high_demand": ["JavaScript", "React", "Node.js", "SQL", "REST API", "HTML", "CSS"],
        "moderate_demand": ["MongoDB", "Express", "Git", "TypeScript", "Bootstrap"],
        "salary_range": (80000, 160000)
    },
    "Web Developer": {
        "high_demand": ["HTML", "CSS", "JavaScript", "React", "Bootstrap", "Responsive Design"],
        "moderate_demand": ["Node.js", "MongoDB", "Git", "REST API"],
        "salary_range": (75000, 150000)
    },
    "AI Engineer": {
        "high_demand": ["Python", "Deep Learning", "NLP", "Computer Vision", "TensorFlow", "PyTorch"],
        "moderate_demand": ["Keras", "Model Deployment", "MLOps", "Git"],
        "salary_range": (95000, 190000)
    },
    "Backend Developer": {
        "high_demand": ["Python", "Node.js", "SQL", "Database Design", "REST API", "Microservices"],
        "moderate_demand": ["Docker", "Kubernetes", "AWS", "Azure", "Git"],
        "salary_range": (85000, 170000)
    },
    "Big Data Engineer": {
        "high_demand": ["Hadoop", "Spark", "SQL", "Data Warehousing", "Python", "Scala"],
        "moderate_demand": ["Hive", "Pig", "Kafka", "ETL Processes"],
        "salary_range": (95000, 180000)
    },
    "Computer Engineer": {
        "high_demand": ["C++", "Python", "Computer Networks", "Operating Systems", "C"],
        "moderate_demand": ["Java", "Database Management", "Embedded Systems", "Git"],
        "salary_range": (70000, 140000)
    },
    "Civil Engineer": {
        "high_demand": ["AutoCAD", "Structural Analysis", "Project Management", "STAAD Pro", "Revit"],
        "moderate_demand": ["Construction Materials", "Surveying", "Geotechnical Engineering"],
        "salary_range": (65000, 130000)
    },
    "Electronics and Electrical Engineer": {
        "high_demand": ["Circuit Design", "Embedded Systems", "MATLAB", "PCB Design", "Microcontrollers"],
        "moderate_demand": ["Arduino", "Power Systems", "Control Systems"],
        "salary_range": (70000, 140000)
    }
}

def get_model():
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer('all-MiniLM-L6-v2')
        except Exception:
            return None
    return _model

# Global pattern cache to avoid recompiling regex patterns
_pattern_cache = None

def _get_cached_patterns():
    """Get or create cached regex patterns for skill matching."""
    global _pattern_cache
    if _pattern_cache is None:
        _pattern_cache = {}
        for skill_id, data in SKILL_ONTOLOGY.items():
            # Create a regex that matches any of the aliases as whole words
            alias_patterns = "|".join([re.escape(a) for a in data["aliases"]])
            _pattern_cache[skill_id] = re.compile(r'\b(' + alias_patterns + r')\b', re.IGNORECASE)
    return _pattern_cache

def normalize_skill(skill_text):
    """Maps a skill string to its canonical ID and name."""
    target = skill_text.lower().strip()
    for skill_id, data in SKILL_ONTOLOGY.items():
        if target in data["aliases"]:
            return skill_id, data["canonical"]
    return None, None

def extract_skills_with_evidence(resume_text):
    """
    Extracts skills and identifies where they were found.
    Uses caching for repeated calls on same text.
    """
    # Check cache first (useful for processing same resume multiple times)
    text_hash = hash(resume_text[:100])
    if text_hash in _skill_extraction_cache:
        return _skill_extraction_cache[text_hash]
    
    found_evidence = {} # skill_id -> [list of matching lines]
    lines = resume_text.split('\n')
    
    # Use cached patterns instead of recompiling every time
    patterns = _get_cached_patterns()

    for line_num, line in enumerate(lines):
        if not line.strip(): continue
        for skill_id, pattern in patterns.items():
            if pattern.search(line):
                if skill_id not in found_evidence:
                    found_evidence[skill_id] = []
                found_evidence[skill_id].append({"line": line_num + 1, "text": line.strip()})
    
    # Cache the result
    _skill_extraction_cache[text_hash] = found_evidence
    
    return found_evidence

def calculate_weighted_score(found_skills, selected_role):
    """
    Calculates a score based on Core (70%) and Secondary (30%) skills.
    """
    role_data = JOB_ROLES.get(selected_role)
    if not role_data:
        return 0, 0, 0 # score, coverage, confidence

    core_req = set(role_data["core_skills"])
    secondary_req = set(role_data["secondary_skills"])
    
    found_set = set(found_skills.keys())
    
    core_matched = found_set & core_req
    secondary_matched = found_set & secondary_req
    
    core_score = len(core_matched) / len(core_req) if core_req else 1.0
    secondary_score = len(secondary_matched) / len(secondary_req) if secondary_req else 1.0
    
    # Weighted average: 70% Core, 30% Secondary
    final_score = (core_score * 0.7 + secondary_score * 0.3) * 100
    
    # Coverage: what percentage of all listed skills were found
    total_req = core_req | secondary_req
    coverage = (len(found_set & total_req) / len(total_req)) * 100 if total_req else 0
    
    # Confidence: heuristic based on amount of text and consistency
    confidence = min(100, (len(found_set) * 5) + (len(found_skills) * 2))
    
    return round(final_score, 1), round(coverage, 1), round(confidence, 1)

def predict_best_job_role(resume_text):
    """
    Predicts the best job role based on matched skills.
    Returns the predicted role and role scores for all available roles.
    """
    found_skills = extract_skills_with_evidence(resume_text)
    found_set = set(found_skills.keys())
    
    role_scores = {}
    
    for role_name, role_data in JOB_ROLES.items():
        core_req = set(role_data["core_skills"])
        secondary_req = set(role_data["secondary_skills"])
        
        core_matched = found_set & core_req
        secondary_matched = found_set & secondary_req
        
        # Core skills are weighted 70%, secondary 30%
        core_score = (len(core_matched) / len(core_req)) if core_req else 0
        secondary_score = (len(secondary_matched) / len(secondary_req)) if secondary_req else 0
        
        final_score = (core_score * 0.7 + secondary_score * 0.3) * 100
        role_scores[role_name] = round(final_score, 1)
    
    # Get the role with highest score
    predicted_role = max(role_scores, key=role_scores.get)
    prediction_confidence = role_scores[predicted_role]
    
    return {
        "predicted_role": predicted_role,
        "confidence": prediction_confidence,
        "all_scores": role_scores
    }

def analyze_experience_relevance(sections, selected_role):
    """
    Calculates how relevant the experience section is to the role.
    """
    exp_text = sections.get("experience", "")
    if not exp_text:
        return 0, "No experience section detected."
    
    model = get_model()
    if not model:
        # Fallback to simple keyword density if model not available
        extracted = extract_skills_with_evidence(exp_text)
        role_skills = set(JOB_ROLES.get(selected_role, {}).get("core_skills", []))
        matches = set(extracted.keys()) & role_skills
        relevance = (len(matches) / len(role_skills)) * 100 if role_skills else 0
        return round(relevance, 1), "Keyword-based relevance (AI model not loaded)."

    from sklearn.metrics.pairwise import cosine_similarity
    
    # Compare experience text with role description/keywords
    role_desc = " ".join(JOB_ROLES.get(selected_role, {}).get("core_skills", []))
    embeddings = model.encode([exp_text, role_desc])
    similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
    
    return round(similarity * 100, 1), "Semantic similarity analysis."

def check_ats_compatibility(text, sections):
    """
    Checks for ATS-friendly formatting.
    """
    issues = []
    
    # Check for standard headings
    required_headers = ["experience", "education", "skills"]
    missing_headers = [h for h in required_headers if not sections.get(h)]
    if missing_headers:
        issues.append(f"Missing standard headings: {', '.join(missing_headers)}")
        
    # Check for readability (line length)
    lines = text.split('\n')
    long_lines = [l for l in lines if len(l) > 150]
    if len(long_lines) > 5:
        issues.append("Dense paragraphs detected. Use bullet points for better ATS readability.")
        
    # Check keyword density (basic)
    word_count = len(text.split())
    if word_count < 200:
        issues.append("Resume content is very brief. Consider adding more detail.")
    elif word_count > 1000:
        issues.append("Resume is quite long. Keep it concise (1-2 pages).")

    return issues

def analyze_resume(parsed_data, selected_role="Data Scientist"):
    resume_text = parsed_data.get("text", "")
    sections = parsed_data.get("sections", {})
    
    # 1. Skill Extraction with Evidence
    found_skills_evidence = extract_skills_with_evidence(resume_text)
    
    # 2. Weighted Scoring
    score, coverage, confidence = calculate_weighted_score(found_skills_evidence, selected_role)
    
    # 3. Experience Relevance
    rel_score, rel_method = analyze_experience_relevance(sections, selected_role)
    
    # 4. ATS Compatibility
    ats_issues = check_ats_compatibility(resume_text, sections)
    
    # 5. Gap Analysis
    role_req = JOB_ROLES.get(selected_role, {})
    all_req = set(role_req.get("core_skills", [])) | set(role_req.get("secondary_skills", []))
    matched_ids = set(found_skills_evidence.keys()) & all_req
    missing_ids = all_req - set(found_skills_evidence.keys())
    
    matched_skills = [SKILL_ONTOLOGY[sid]["canonical"] for sid in matched_ids if sid in SKILL_ONTOLOGY]
    missing_skills = [SKILL_ONTOLOGY[sid]["canonical"] for sid in missing_ids if sid in SKILL_ONTOLOGY]
    
    # 7. Job Market Fit Analysis
    job_market = analyze_job_market_fit(matched_skills, missing_skills, selected_role, coverage, rel_score)
    
    # 8. Strengths & Weaknesses
    strengths_weaknesses = analyze_strengths_weaknesses(matched_skills, missing_skills, found_skills_evidence, sections)
    
    # 6. Questions
    hr_questions = generate_hr_questions(resume_text)
    tech_questions = generate_technical_questions(resume_text)

    suggestions = []
    if missing_skills:
        suggestions.append("Try working on: " + ", ".join(missing_skills[:5]) + "...")
    if ats_issues:
        suggestions.extend(ats_issues[:2])
    if rel_score < 40:
        suggestions.append("Gain more experience and align your background with the requirements of this role.")

    return {
        "score": score,
        "coverage": coverage,
        "confidence": confidence,
        "relevance_score": rel_score,
        "relevance_method": rel_method,
        "suggestions": suggestions,
        "hr_questions": hr_questions,
        "tech_questions": tech_questions,
        "skill_gap": {
            "missing_skills": sorted(missing_skills),
            "matched_skills": sorted(matched_skills),
            "evidence": found_skills_evidence
        },
        "sections_detected": [k for k, v in sections.items() if v],
        "job_market": job_market,
        "strengths_weaknesses": strengths_weaknesses
    }

def analyze_job_market_fit(matched_skills, missing_skills, selected_role, coverage, relevance):
    """
    Analyzes job market demand for skills and estimates salary range.
    """
    demand_data = SKILL_DEMAND_MAP.get(selected_role, {})
    high_demand_skills = demand_data.get("high_demand", [])
    moderate_demand_skills = demand_data.get("moderate_demand", [])
    salary_range = demand_data.get("salary_range", (50000, 120000))
    
    # Categorize matched skills by demand
    high_demand_matched = [s for s in matched_skills if s in high_demand_skills]
    moderate_demand_matched = [s for s in matched_skills if s in moderate_demand_skills]
    
    # Categorize missing skills by demand
    high_demand_missing = [s for s in missing_skills if s in high_demand_skills]
    
    # Calculate salary adjustment based on fit
    salary_multiplier = min(1.5, 0.7 + (coverage / 100) * 0.5 + (relevance / 100) * 0.3)
    adjusted_salary_min = int(salary_range[0] * salary_multiplier)
    adjusted_salary_max = int(salary_range[1] * salary_multiplier)
    
    return {
        "high_demand_matched": high_demand_matched[:5],
        "moderate_demand_matched": moderate_demand_matched[:3],
        "gap_areas": high_demand_missing[:5],
        "salary_range": (adjusted_salary_min, adjusted_salary_max),
        "market_fit": "In High Demand" if len(high_demand_matched) >= 4 else "Moderate Demand" if len(high_demand_matched) >= 2 else "Gap Areas"
    }

def analyze_strengths_weaknesses(matched_skills, missing_skills, found_skills_evidence, sections):
    """
    Identifies top strengths, weaknesses, and actionable improvement steps.
    """
    # Top 3 Strengths
    strengths = matched_skills[:3] if matched_skills else ["Resume structure", "Content clarity"]
    
    # Top 3 Weaknesses
    weaknesses = missing_skills[:3] if missing_skills else ["Skill breadth", "Experience details"]
    
    # Top 3 Actionable Steps
    action_steps = []
    
    if missing_skills:
        action_steps.append(f"Learn {missing_skills[0]} - high-demand skill for this role")
    if not sections.get("experience") or len(sections.get("experience", "")) < 200:
        action_steps.append("Expand experience section with more detailed achievement descriptions")
    if not sections.get("certifications") or len(sections.get("certifications", "")) < 50:
        action_steps.append("Add relevant certifications/courses to strengthen credentials")
    
    if len(action_steps) < 3:
        action_steps.append("Practice interview questions specific to your target role")
    
    return {
        "strengths": strengths[:3],
        "weaknesses": weaknesses[:3],
        "action_steps": action_steps[:3]
    }
