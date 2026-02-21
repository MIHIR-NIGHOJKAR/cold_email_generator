"""
Main entry point for the Cold Mail Generator.
"""

import os
import time
import logging
import schedule
from datetime import datetime

from modules.scraper import JobScraper
from modules.data_processor import DataProcessor
from modules.matcher import ResumeMatcher
from modules.email_generator import EmailGenerator
from modules.email_sender import EmailSender
from modules.follow_up import FollowUpManager
from utils.db_manager import DBManager
from utils.logger import setup_logger
from config import SCRAPE_INTERVAL_HOURS, PROCESS_INTERVAL_HOURS

# Set up logging
setup_logger()
logger = logging.getLogger(__name__)

def ensure_directories():
    """Ensure all necessary directories exist."""
    os.makedirs("data", exist_ok=True)
    logger.info("Checked and created necessary directories")

def scrape_jobs():
    """Run the job scraping process."""
    logger.info("Starting job scraping process")
    scraper = JobScraper()
    new_jobs = scraper.scrape_all_sites()
    logger.info(f"Scraped {len(new_jobs)} new job listings")
    
    processor = DataProcessor()
    processed_jobs = processor.process_jobs(new_jobs)
    processor.store_jobs(processed_jobs)
    logger.info(f"Processed and stored {len(processed_jobs)} jobs")

def process_applications():
    """Process job applications, match with resume, and send emails."""
    logger.info("Starting job application process")
    
    # Initialize components
    db_manager = DBManager()
    matcher = ResumeMatcher()
    email_gen = EmailGenerator()
    email_sender = EmailSender()
    
    # Get new jobs that haven't been processed
    new_jobs = db_manager.get_jobs_by_status("new")
    logger.info(f"Found {len(new_jobs)} new jobs to process")
    
    for job in new_jobs:
        # Match job with resume
        match_score, matching_skills = matcher.match(job)
        
        if match_score >= matcher.threshold:
            logger.info(f"Job {job['id']} is a good match ({match_score:.2f}). Generating email.")
            
            # Generate email content
            email_content = email_gen.generate_initial_email(
                job, 
                matching_skills=matching_skills,
                match_score=match_score
            )
            
            # Send email
            if email_sender.send_email(job['contact_email'], email_content, job['title']):
                # Update job status
                db_manager.update_job_status(job['id'], "applied")
                
                # Record email in database
                db_manager.add_email(
                    job_id=job['id'],
                    email_type="initial",
                    email_content=email_content,
                    status="sent"
                )
                logger.info(f"Successfully applied to job {job['id']}")
            else:
                logger.error(f"Failed to send email for job {job['id']}")
        else:
            logger.info(f"Job {job['id']} is not a good match ({match_score:.2f}). Skipping.")
            db_manager.update_job_status(job['id'], "not_matched")

def check_follow_ups():
    """Check for and send follow-up emails."""
    logger.info("Checking for follow-up emails")
    follow_up_manager = FollowUpManager()
    follow_up_manager.process_follow_ups()

def main():
    """Main function to set up and run the Cold Mail Generator."""
    logger.info("Starting Cold Mail Generator")
    ensure_directories()
    
    # Setup database
    db_manager = DBManager()
    db_manager.initialize_db()
    
    # Schedule recurring tasks
    schedule.every(SCRAPE_INTERVAL_HOURS).hours.do(scrape_jobs)
    schedule.every(PROCESS_INTERVAL_HOURS).hours.do(process_applications)
    schedule.every().day.at("09:00").do(check_follow_ups)
    
    # Run once at startup
    scrape_jobs()
    process_applications()
    check_follow_ups()
    
    # Keep the scheduler running
    logger.info("Entering main loop")
    while True:
        schedule.run_pending()
        time.sleep(60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Cold Mail Generator stopped by user")
    except Exception as e:
        logger.critical(f"Critical error occurred: {e}", exc_info=True)
