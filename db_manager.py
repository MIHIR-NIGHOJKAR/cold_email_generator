"""
Database manager utility for handling database operations.
"""
import os
import logging
import sqlite3
from datetime import datetime
from config import DB_PATH, DB_TABLES

logger = logging.getLogger(__name__)

class DBManager:
    """Class to manage database operations."""
    
    def __init__(self):
        """Initialize the DBManager."""
        self.db_path = DB_PATH
        self.tables = DB_TABLES
        
        # Ensure the data directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    def get_connection(self):
        """
        Get a connection to the SQLite database.
        
        Returns:
            sqlite3.Connection: Database connection
        """
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row  # Return rows as dictionaries
            return conn
        except Exception as e:
            logger.error(f"Error connecting to database: {e}", exc_info=True)
            raise
    
    def initialize_db(self):
        """
        Initialize the database by creating necessary tables.
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Create each table defined in config
            for table_name, create_sql in self.tables.items():
                cursor.execute(create_sql)
            
            conn.commit()
            logger.info("Database initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error initializing database: {e}", exc_info=True)
            return False
            
        finally:
            if 'conn' in locals():
                conn.close()
    
    def add_job(self, job):
        """
        Add a job to the database.
        
        Args:
            job (dict): Job dictionary
            
        Returns:
            int: Job ID in the database
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Prepare query and data
            query = """
                INSERT INTO jobs (
                    job_id, title, company, location, description, 
                    url, contact_email, date_posted, date_scraped, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            data = (
                job.get('job_id', ''),
                job.get('title', ''),
                job.get('company', ''),
                job.get('location', ''),
                job.get('description', ''),
                job.get('url', ''),
                job.get('contact_email', ''),
                job.get('date_posted', ''),
                job.get('date_scraped', datetime.now().isoformat()),
                job.get('status', 'new')
            )
            
            cursor.execute(query, data)
            conn.commit()
            
            # Return the ID of the inserted row
            return cursor.lastrowid
            
        except Exception as e:
            logger.error(f"Error adding job to database: {e}", exc_info=True)
            return None
        finally:
            if 'conn' in locals():
                conn.close()
    
    def update_job_status(self, job_id, status, additional_data=None):
        """
        Update job status in the database.
        
        Args:
            job_id (int): Job ID in the database
            status (str): New status of the job
            additional_data (dict, optional): Additional data to update
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            query = "UPDATE jobs SET status = ?, last_updated = ? WHERE id = ?"
            data = (status, datetime.now().isoformat(), job_id)
            
            cursor.execute(query, data)
            
            # If additional data is provided, update those fields too
            if additional_data and isinstance(additional_data, dict):
                for field, value in additional_data.items():
                    if field not in ['id', 'status', 'last_updated']:  # Skip these fields
                        update_query = f"UPDATE jobs SET {field} = ? WHERE id = ?"
                        cursor.execute(update_query, (value, job_id))
            
            conn.commit()
            return True
            
        except Exception as e:
            logger.error(f"Error updating job status: {e}", exc_info=True)
            return False
        finally:
            if 'conn' in locals():
                conn.close()
    
    def get_job_by_id(self, job_id):
        """
        Get a job by its database ID.
        
        Args:
            job_id (int): Job ID in the database
            
        Returns:
            dict: Job data as a dictionary
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            query = "SELECT * FROM jobs WHERE id = ?"
            cursor.execute(query, (job_id,))
            
            job = cursor.fetchone()
            return dict(job) if job else None
            
        except Exception as e:
            logger.error(f"Error retrieving job by ID: {e}", exc_info=True)
            return None
        finally:
            if 'conn' in locals():
                conn.close()
    
    def get_jobs_by_status(self, status):
        """
        Get all jobs with a specific status.
        
        Args:
            status (str): Status to filter by
            
        Returns:
            list: List of job dictionaries
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            query = "SELECT * FROM jobs WHERE status = ?"
            cursor.execute(query, (status,))
            
            jobs = cursor.fetchall()
            return [dict(job) for job in jobs]
            
        except Exception as e:
            logger.error(f"Error retrieving jobs by status: {e}", exc_info=True)
            return []
        finally:
            if 'conn' in locals():
                conn.close()
    
    def add_email(self, job_id, email_type, content, sent_at=None):
        """
        Add an email record to the database.
        
        Args:
            job_id (int): Associated job ID
            email_type (str): Type of email (e.g., 'initial', 'follow_up')
            content (str): Email content
            sent_at (str, optional): Timestamp when email was sent
            
        Returns:
            int: Email ID in the database
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            if sent_at is None:
                sent_at = datetime.now().isoformat()
            
            query = """
                INSERT INTO emails (
                    job_id, email_type, content, sent_at, status
                ) VALUES (?, ?, ?, ?, ?)
            """
            
            data = (job_id, email_type, content, sent_at, 'sent')
            
            cursor.execute(query, data)
            conn.commit()
            
            return cursor.lastrowid
            
        except Exception as e:
            logger.error(f"Error adding email to database: {e}", exc_info=True)
            return None
        finally:
            if 'conn' in locals():
                conn.close()
    
    def get_emails_for_job(self, job_id):
        """
        Get all emails for a specific job.
        
        Args:
            job_id (int): Job ID
            
        Returns:
            list: List of email dictionaries
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            query = "SELECT * FROM emails WHERE job_id = ? ORDER BY sent_at ASC"
            cursor.execute(query, (job_id,))
            
            emails = cursor.fetchall()
            return [dict(email) for email in emails]
            
        except Exception as e:
            logger.error(f"Error retrieving emails for job: {e}", exc_info=True)
            return []
        finally:
            if 'conn' in locals():
                conn.close()
    
    def get_jobs_needing_follow_up(self, days_since_email=7):
        """
        Get jobs that need a follow-up email.
        
        Args:
            days_since_email (int): Number of days since last email
            
        Returns:
            list: List of job dictionaries
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Get current date/time
            now = datetime.now()
            
            # SQL query to find jobs that need follow-up
            query = """
                SELECT j.* FROM jobs j
                JOIN emails e ON j.id = e.job_id
                WHERE j.status = 'waiting_response'
                GROUP BY j.id
                HAVING MAX(datetime(e.sent_at)) < datetime(?)
                AND (
                    SELECT COUNT(*) FROM emails
                    WHERE job_id = j.id AND email_type = 'follow_up'
                ) < 3
            """
            
            # Calculate the date threshold for follow-up
            threshold_date = now.replace(day=now.day - days_since_email).isoformat()
            
            cursor.execute(query, (threshold_date,))
            
            jobs = cursor.fetchall()
            return [dict(job) for job in jobs]
            
        except Exception as e:
            logger.error(f"Error finding jobs needing follow-up: {e}", exc_info=True)
            return []
        finally:
            if 'conn' in locals():
                conn.close()
    
    def close_job(self, job_id, reason):
        """
        Mark a job as closed in the database.
        
        Args:
            job_id (int): Job ID
            reason (str): Reason for closing the job
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            query = """
                UPDATE jobs 
                SET status = 'closed', 
                    closed_reason = ?,
                    closed_at = ?,
                    last_updated = ?
                WHERE id = ?
            """
            
            now = datetime.now().isoformat()
            data = (reason, now, now, job_id)
            
            cursor.execute(query, data)
            conn.commit()
            
            return True
            
        except Exception as e:
            logger.error(f"Error closing job: {e}", exc_info=True)
            return False
        finally:
            if 'conn' in locals():
                conn.close()
    
    def check_job_exists(self, company, title, url):
        """
        Check if a job already exists in the database.
        
        Args:
            company (str): Company name
            title (str): Job title
            url (str): Job URL
            
        Returns:
            bool: True if job exists, False otherwise
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # First try to match by URL
            if url:
                query = "SELECT COUNT(*) FROM jobs WHERE url = ?"
                cursor.execute(query, (url,))
                count = cursor.fetchone()[0]
                if count > 0:
                    return True
            
            # Then try to match by company and title
            if company and title:
                query = "SELECT COUNT(*) FROM jobs WHERE company = ? AND title = ?"
                cursor.execute(query, (company, title))
                count = cursor.fetchone()[0]
                return count > 0
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking if job exists: {e}", exc_info=True)
            return False
        finally:
            if 'conn' in locals():
                conn.close()
