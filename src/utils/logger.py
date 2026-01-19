"""Logging utilities for the WordPress AdSense Agent"""

import logging
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional

class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors for console output"""

    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[37m',       # White
        'SUCCESS': '\033[92m',    # Bright Green
        'WARNING': '\033[93m',    # Yellow
        'ERROR': '\033[91m',      # Red
        'CRITICAL': '\033[91m\033[1m',  # Bold Red
        'PHASE': '\033[95m\033[1m',     # Bold Magenta
        'RESET': '\033[0m'
    }

    def format(self, record):
        # Add color based on level
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = f"{self.COLORS[levelname]}{levelname}{self.COLORS['RESET']}"
            record.msg = f"{self.COLORS[levelname]}{record.msg}{self.COLORS['RESET']}"

        return super().format(record)

class AgentLogger:
    """Logger for the AdSense Agent with console and file output"""

    # Add custom log level for SUCCESS
    SUCCESS_LEVEL = 25
    PHASE_LEVEL = 35

    def __init__(self, name: str, log_dir: Path):
        """
        Initialize logger

        Args:
            name: Logger name
            log_dir: Directory for log files
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)

        # Add custom levels
        logging.addLevelName(self.SUCCESS_LEVEL, 'SUCCESS')
        logging.addLevelName(self.PHASE_LEVEL, 'PHASE')

        # Create log directory
        log_dir.mkdir(exist_ok=True)

        # Create log file with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = log_dir / f"agent_{timestamp}.log"

        # Console handler with colors
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = ColoredFormatter(
            '%(message)s'
        )
        console_handler.setFormatter(console_formatter)

        # File handler without colors
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)

        # Add handlers
        self.logger.addHandler(console_handler)
        self.logger.addHandler(file_handler)

        self.log_file = log_file

    def debug(self, message: str):
        """Log debug message"""
        self.logger.debug(message)

    def info(self, message: str):
        """Log info message"""
        self.logger.info(message)

    def success(self, message: str):
        """Log success message"""
        self.logger.log(self.SUCCESS_LEVEL, message)

    def warning(self, message: str):
        """Log warning message"""
        self.logger.warning(message)

    def error(self, message: str):
        """Log error message"""
        self.logger.error(message)

    def critical(self, message: str):
        """Log critical message"""
        self.logger.critical(message)

    def phase(self, message: str):
        """Log phase header"""
        self.logger.log(self.PHASE_LEVEL, f"\n{'='*60}\n{message}\n{'='*60}\n")

    def get_log_file(self) -> Path:
        """Get the current log file path"""
        return self.log_file
