"""
Web scraping module for retrieving job listings from various job websites.
"""

import time
import random
import logging
import requests
from datetime import datetime
from bs4 import BeautifulSoup
from urllib.parse import urlencode

from config import JOB_SEARCH_KEYWORDS, JOB_WEBSITES

logger = logging.getLogger(__name__)

class JobScraper:
    """Class to scrape job listings from various websites."""
    
    def __init__(self):
        """Initialize the JobScraper."""
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        }
        self.session = requests.Session()
        
    def scrape_all_sites(self):
        """Scrape all configured job websites."""
        all_jobs = []
        
        for keyword in JOB_SEARCH_KEYWORDS:
            logger.info(f"Scraping jobs for keyword: {keyword}")
            
            for site_name, site_config in JOB_WEBSITES.items():
                try:
                    logger.info(f"Scraping from {site_name} for {keyword}")
                    site_jobs = self._scrape_site(site_name, site_config, keyword)
                    all_jobs.extend(site_jobs)
                    logger.info(f"Found {len(site_jobs)} jobs from {site_name} for {keyword}")
                    
                    # Be respectful with rate limiting
                    time.sleep(random.uniform(2, 5))
                except Exception as e:
                    logger.error(f"Error scraping {site_name}: {e}", exc_info=True)
        
        return all_jobs
    
    def _scrape_site(self, site_name, site_config, keyword):
        """Scrape a specific job website."""
        if site_name == "linkedin":
            return self._scrape_linkedin(site_config, keyword)
        elif site_name == "indeed":
            return self._scrape_indeed(site_config, keyword)
        else:
            logger.warning(f"Scraping for {site_name} not implemented")
            return []
    
    def _scrape_linkedin(self, site_config, keyword):
        """Scrape job listings from LinkedIn."""
        jobs = []
        
        # Set up search parameters
        params = site_config['search_params'].copy()
        params["keywords"] = keyword
        
        # Construct URL
        url = site_config['url'] + "?" + urlencode(params)
        
        try:
            response = self.session.get(url, headers=self.headers)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            job_cards = soup.select('.job-search-card')
            
            for card in job_cards:
                try:
                    # Extract job information
                    job_id = card.get('data-id', '')
                    job_title_elem = card.select_one('.job-search-card__title')
                    company_elem = card.select_one('.job-search-card__company-name')
                    location_elem = card.select_one('.job-search-card__location')
                    date_elem = card.select_one('.job-search-card__listdate')
                    url_elem = card.select_one('a.job-search-card__link')
                    
                    job_info = {
                        'job_id': f"linkedin_{job_id}",
                        'title': job_title_elem.text.strip() if job_title_elem else "Unknown Title",
                        'company': company_elem.text.strip() if company_elem else "Unknown Company",
                        'location': location_elem.text.strip() if location_elem else "Unknown Location",
                        'description': self._fetch_job_description(url_elem['href']) if url_elem and 'href' in url_elem.attrs else "",
                        'url': url_elem['href'] if url_elem and 'href' in url_elem.attrs else "",
                        'date_posted': date_elem.text.strip() if date_elem else "Unknown",
                        'date_scraped': datetime.now().isoformat(),
                        'source': 'linkedin',
                        'contact_email': self._extract_contact_email(url_elem['href']) if url_elem and 'href' in url_elem.attrs else ""
                    }
                    
                    jobs.append(job_info)
                except Exception as e:
                    logger.error(f"Error processing LinkedIn job card: {e}")
                    continue
                    
            return jobs
            
        except Exception as e:
            logger.error(f"Error in LinkedIn scraping: {e}", exc_info=True)
            return []
    
    def _scrape_indeed(self, site_config, keyword):
        """Scrape job listings from Indeed."""
        jobs = []
        
        # Set up search parameters
        params = site_config['search_params'].copy()
        params["q"] = keyword
        
        # Construct URL
        url = site_config['url'] + "?" + urlencode(params)
        
        try:
            response = self.session.get(url, headers=self.headers)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            job_cards = soup.select('.job_seen_beacon')
            
            for card in job_cards:
                try:
                    # Extract job information
                    job_id = card.get('data-jk', '')
                    job_title_elem = card.select_one('.jobTitle span')
                    company_elem = card.select_one('.companyName')
                    location_elem = card.select_one('.companyLocation')
                    url_elem = card.select_one('a.jcs-JobTitle')
                    
                    job_url = f"https://www.indeed.com/viewjob?jk={job_id}" if job_id else ""
                    
                    job_info = {
                        'job_id': f"indeed_{job_id}",
                        'title': job_title_elem.text.strip() if job_title_elem else "Unknown Title",
                        'company': company_elem.text.strip() if company_elem else "Unknown Company",
                        'location': location_elem.text.strip() if location_elem else "Unknown Location",
                        'description': self._fetch_job_description(job_url) if job_url else "",
                        'url': job_url,
                        'date_posted': "Recent",  # Indeed doesn't always show exact dates on listing cards
                        'date_scraped': datetime.now().isoformat(),
                        'source': 'indeed',
                        'contact_email': self._extract_contact_email(job_url) if job_url else ""
                    }
                    
                    jobs.append(job_info)
                except Exception as e:
                    logger.error(f"Error processing Indeed job card: {e}")
                    continue
                    
            return jobs
            
        except Exception as e:
            logger.error(f"Error in Indeed scraping: {e}", exc_info=True)
            return []
    
    def _fetch_job_description(self, job_url):
        """Fetch the full job description from a job's detail page."""
        try:
            # Be respectful with rate limiting
            time.sleep(random.uniform(1, 3))
            
            response = self.session.get(job_url, headers=self.headers)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Different sites have different structures
            if "linkedin.com" in job_url:
                description_elem = soup.select_one('.description__text')
                return description_elem.text.strip() if description_elem else ""
            elif "indeed.com" in job_url:
                description_elem = soup.select_one('#jobDescriptionText')
                return description_elem.text.strip() if description_elem else ""
            else:
                # Generic approach
                description_elems = soup.select('.job-description, .description, [class*=description]')
                if description_elems:
                    return " ".join([elem.text.strip() for elem in description_elems])
                return ""
                
        except Exception as e:
            logger.error(f"Error fetching job description: {e}")
            return ""
    
    def _extract_contact_email(self, job_url):
        """Extract HR or contact email from the job description page."""
        try:
            description = self._fetch_job_description(job_url)
            
            # Very basic email extraction - would need more sophisticated regex in production
            import re
            email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
            emails = re.findall(email_pattern, description)
            
            if emails:
                # Filter out common false positives
                filtered_emails = [email for email in emails if not ('example.com' in email or 'domain.com' in email)]
                return filtered_emails[0] if filtered_emails else ""
            
            return ""
            
        except Exception as e:
            logger.error(f"Error extracting contact email: {e}")
            return ""
