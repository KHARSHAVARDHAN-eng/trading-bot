import logging
import os
from logging.handlers import RotatingFileHandler

def setup_logger():
    # Ensure logs directory is relative to the project root
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    log_dir = os.path.join(base_dir, "logs")
    
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    log_path = os.path.join(log_dir, "app.log")

    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        # Use rotating file to prevent app.log from growing endlessly
        file_handler = RotatingFileHandler(log_path, maxBytes=5 * 1024 * 1024, backupCount=2)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger

logger = setup_logger()
