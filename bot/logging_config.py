"""
Logging Configuration Module
Sets up structured logging for API requests, responses, and errors
"""

import logging
import logging.handlers
import os
from pathlib import Path
from datetime import datetime


class LoggerConfig:
    """Configure and provide logger instances"""

    LOG_DIR = Path("logs")
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

    @classmethod
    def ensure_log_dir(cls) -> Path:
        """Create logs directory if it doesn't exist"""
        cls.LOG_DIR.mkdir(exist_ok=True)
        return cls.LOG_DIR

    @classmethod
    def get_logger(cls, name: str, level: int = logging.INFO) -> logging.Logger:
        """
        Get a configured logger instance
        
        Args:
            name: Logger name (typically __name__)
            level: Logging level (default: INFO)
            
        Returns:
            Configured logger instance
        """
        cls.ensure_log_dir()
        logger = logging.getLogger(name)
        logger.setLevel(level)

        # Only add handlers if they don't exist (prevent duplicates)
        if not logger.handlers:
            # Console handler
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)
            console_formatter = logging.Formatter(cls.LOG_FORMAT, cls.LOG_DATE_FORMAT)
            console_handler.setFormatter(console_formatter)
            logger.addHandler(console_handler)

            # File handler - daily rotation
            log_file = cls.LOG_DIR / f"trading_bot_{datetime.now().strftime('%Y%m%d')}.log"
            file_handler = logging.handlers.RotatingFileHandler(
                log_file,
                maxBytes=10 * 1024 * 1024,  # 10 MB
                backupCount=5
            )
            file_handler.setLevel(level)
            file_formatter = logging.Formatter(cls.LOG_FORMAT, cls.LOG_DATE_FORMAT)
            file_handler.setFormatter(file_formatter)
            logger.addHandler(file_handler)

            # API-specific log file
            api_log_file = cls.LOG_DIR / f"api_calls_{datetime.now().strftime('%Y%m%d')}.log"
            api_handler = logging.handlers.RotatingFileHandler(
                api_log_file,
                maxBytes=10 * 1024 * 1024,
                backupCount=5
            )
            api_handler.setLevel(logging.DEBUG)
            api_handler.setFormatter(file_formatter)

        return logger
