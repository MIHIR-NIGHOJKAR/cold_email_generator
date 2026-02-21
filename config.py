"""
Configuration settings for the Cold Mail Generator application.
"""

# Job search parameters
JOB_SEARCH_KEYWORDS = ["Software Engineer", "Python Developer", "Data Scientist"]
JOB_WEBSITES = {
    "linkedin": {
        "url": "https://www.linkedin.com/jobs/search/",
        "search_params": {
            "keywords": "",  # Will be filled from JOB_SEARCH_KEYWORDS
            "location": "United States",
            "f_TP": "1,2,3,4",  # Past month
        },
    },
    "indeed": {
        "url": "https://www.indeed.com/jobs",
        "search_params": {
            "q": "",  # Will be filled from JOB_SEARCH_KEYWORDS
            "l": "Remote",
        },
    },
}

# Database settings
DB_PATH = "data/job_database.sqlite"
DB_TABLES = {
    "jobs": """
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id TEXT UNIQUE,
            title TEXT,
            company TEXT,
            location TEXT,
            description TEXT,
            url TEXT,
            contact_email TEXT,
            date_posted TEXT,
            date_scraped TEXT,
            status TEXT DEFAULT 'new'
        )
    """,
    "emails": """
        CREATE TABLE IF NOT EXISTS emails (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_id INTEGER,
            email_type TEXT,  
            sent_date TEXT,
            email_content TEXT,
            status TEXT,
            FOREIGN KEY (job_id) REFERENCES jobs (id)
        )
    """,
}

# Resume settings
RESUME_PATH = "data/resume.pdf"
RESUME_TEXT_PATH = "data/resume.txt"

# Email settings
EMAIL_CONFIG = {
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "email_address": "your.email@gmail.com",
    "password": "",  # Don't hardcode; use environment variables
    "sender_name": "Your Name",
}

# Email templates
EMAIL_TEMPLATES = {
    "initial": """
Dear {hr_name},

I hope this email finds you well. I came across the {job_title} position at {company_name} and was immediately drawn to the opportunity because my background in {matching_skills} aligns perfectly with what you're looking for.

{personalized_paragraph}

I've attached my resume for your consideration. I would welcome the chance to discuss how my skills and experience can contribute to {company_name}'s continued success.

Thank you for your time and consideration.

Best regards,
{sender_name}
    """,
    "follow_up": """
Dear {hr_name},

I hope you're doing well. I wanted to follow up on my application for the {job_title} position that I submitted on {initial_date}.

I remain very interested in this opportunity and would appreciate any update you might have regarding the status of my application.

Thank you for your time.

Best regards,
{sender_name}
    """,
}

# Matching parameters
MATCHING_THRESHOLD = 0.6  # Minimum score to consider a job a good match

# Follow-up settings
FOLLOW_UP_DAYS = 7  # Send follow-up after 7 days of no response
MAX_FOLLOW_UPS = 2  # Maximum number of follow-up emails to send

# Scheduling settings
SCRAPE_INTERVAL_HOURS = 24  # Scrape job sites every 24 hours
PROCESS_INTERVAL_HOURS = 6  # Process jobs and send emails every 6 hours
