"""Logging configuration using loguru"""

import sys
from pathlib import Path
from loguru import logger
from typing import Optional

from ..config import get_settings


_initialized = False


def setup_logging() -> None:
    """Setup logging configuration"""
    global _initialized
    
    if _initialized:
        return
    
    settings = get_settings()
    
    # Remove default handler
    logger.remove()
    
    # Add console handler with colors
    logger.add(
        sys.stderr,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
        level=settings.log_level,
        colorize=True
    )
    
    # Add file handler
    log_file = settings.logs_dir / "creatorkit.log"
    logger.add(
        log_file,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} - {message}",
        level="DEBUG",
        rotation="10 MB",
        retention="7 days",
        compression="zip"
    )
    
    _initialized = True
    logger.info("Logging initialized")


def get_logger(name: str):
    """Get a logger instance"""
    if not _initialized:
        setup_logging()
    
    return logger.bind(name=name)
