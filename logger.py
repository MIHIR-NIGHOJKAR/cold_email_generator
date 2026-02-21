"""
Logging utility for the Cold Mail Generator.
Configures logging for all modules in the application.
"""

import os
import logging
from logging.handlers import RotatingFileHandler
import sys
from datetime import datetime
from config import LOG_DIR, LOG_LEVEL

def setup_logger(name='cold_mail_generator'):
    """
    Set up and configure the logger.
    
    Args:
        name (str): Name of the logger
        
    Returns:
        logging.Logger: Configured logger object
    """
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, LOG_LEVEL))
    
    # Ensure log directory exists
    os.makedirs(LOG_DIR, exist_ok=True)
    
    # Create log file path with timestamp
    timestamp = datetime.now().strftime("%Y%m%d")
    log_file = os.path.join(LOG_DIR, f'{name}_{timestamp}.log')
    
    # Configure handlers if not already configured
    if not logger.handlers:
        # File handler with rotation (max 5MB, keep 5 backups)
        file_handler = RotatingFileHandler(
            log_file, maxBytes=5*1024*1024, backupCount=5
        )
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
    
    return logger

def get_module_logger(module_name):
    """
    Get a logger for a specific module.
    
    Args:
        module_name (str): Name of the module
        
    Returns:
        logging.Logger: Logger for the specified module
    """
    # Setup main logger if not already configured
    setup_logger()
    
    # Return module-specific logger
    return logging.getLogger(f'cold_mail_generator.{module_name}')

# Create a logger for this module
logger = get_module_logger('utils.logger')
logger.debug("Logger utility initialized")

class LoggerContext:
    """
    Context manager for logging operations with timing information.
    
    Example:
        with LoggerContext(logger, "Processing job data"):
            process_job_data()
    """
    
    def __init__(self, logger, operation_name):
        """
        Initialize the context manager.
        
        Args:
            logger (logging.Logger): Logger to use
            operation_name (str): Name of the operation being performed
        """
        self.logger = logger
        self.operation_name = operation_name
        self.start_time = None
    
    def __enter__(self):
        """Log the start of the operation and record the start time."""
        self.start_time = datetime.now()
        self.logger.info(f"Starting: {self.operation_name}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Log the end of the operation with duration and any exceptions.
        
        Args:
            exc_type: Exception type if an exception occurred
            exc_val: Exception value if an exception occurred
            exc_tb: Exception traceback if an exception occurred
        """
        duration = datetime.now() - self.start_time
        
        if exc_type is not None:
            self.logger.error(
                f"Error during {self.operation_name}: {exc_val}",
                exc_info=(exc_type, exc_val, exc_tb)
            )
        else:
            self.logger.info(
                f"Completed: {self.operation_name} in {duration.total_seconds():.2f} seconds"
            )
