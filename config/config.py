import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'change-this-to-a-secret-in-prod'
    
    # LinkedIn API Configuration
    LINKEDIN_CLIENT_ID = os.environ.get('LINKEDIN_CLIENT_ID') or '77rxfmk3ij4qnd'
    LINKEDIN_CLIENT_SECRET = os.environ.get('LINKEDIN_CLIENT_SECRET')
    LINKEDIN_REDIRECT_URI = os.environ.get('LINKEDIN_REDIRECT_URI') or 'http://localhost:5000/linkedin/callback'
    
    # LinkedIn API URLs
    LINKEDIN_AUTH_URL = 'https://www.linkedin.com/oauth/v2/authorization'
    LINKEDIN_TOKEN_URL = 'https://www.linkedin.com/oauth/v2/accessToken'
    LINKEDIN_PROFILE_URL = 'https://api.linkedin.com/v2/people/~:(id,firstName,lastName,headline,summary,location,industry,positions,educations,skills)'
    LINKEDIN_EMAIL_URL = 'https://api.linkedin.com/v2/emailAddress?q=members&projection=(elements*(handle~))'
    LINKEDIN_OPENID_URL = 'https://api.linkedin.com/v2/userinfo'
    
    # File Upload Configuration
    UPLOAD_FOLDER = "uploads"
    ALLOWED_EXTENSIONS = {"pdf", "txt", "docx"}
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
    
    # RapidAPI JSearch Configuration
    JSEARCH_API_KEY = os.environ.get('JSEARCH_API_KEY') or 'e715a2e65amsh621bb9090866e34p1200efjsn1e1618ec8bce'
    JSEARCH_API_HOST = 'jsearch.p.rapidapi.com'
    JSEARCH_BASE_URL = 'https://jsearch.p.rapidapi.com'
