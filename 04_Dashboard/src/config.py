"""
Apex Mobility & Engineering Ltd. - Central Configuration Module
Unified configuration manager supporting environment-based PostgreSQL connections
and self-contained CSV demonstration mode.
"""

import os
from pathlib import Path

# Attempt to load .env file from project root or current working directory
try:
    from dotenv import load_dotenv
    # Look for .env in current directory, parent directories
    env_paths = [
        Path.cwd() / ".env",
        Path(__file__).parent / ".env",
        Path(__file__).parent.parent / ".env",
        Path(__file__).parent.parent.parent / ".env"
    ]
    for p in env_paths:
        if p.exists():
            load_dotenv(p)
            break
except ImportError:
    pass


class Config:
    """Central configuration class for Financial Intelligence Terminal."""

    # Application Metadata
    APP_NAME = "Financial Intelligence Terminal"
    COMPANY_NAME = "Apex Mobility & Engineering Ltd."
    COMPANY_CIN = "L34100MH2018PLC312456"
    REPORTING_CURRENCY = "INR (₹)"
    DEFAULT_UNIT = "Crores (₹ Cr)"
    
    # Financial Statement Configuration
    FISCAL_YEARS = ["FY2021-22", "FY2022-23", "FY2023-24", "FY2024-25", "FY2025-26"]
    REPORTING_BASES = ["STANDALONE", "CONSOLIDATED"]
    DEFAULT_FISCAL_YEAR = "FY2025-26"
    DEFAULT_REPORTING_BASIS = "STANDALONE"

    # Database Configuration (Strictly from Environment Variables)
    DATABASE_URL = os.environ.get("DATABASE_URL")
    DB_HOST = os.environ.get("DB_HOST")
    DB_PORT = os.environ.get("DB_PORT", "5432")
    DB_NAME = os.environ.get("DB_NAME")
    DB_USER = os.environ.get("DB_USER")
    DB_PASSWORD = os.environ.get("DB_PASSWORD")

    @classmethod
    def get_database_url(cls):
        """Constructs or retrieves database connection URL without hardcoded credentials."""
        if cls.DATABASE_URL:
            return cls.DATABASE_URL
        if cls.DB_HOST and cls.DB_NAME and cls.DB_USER:
            pwd = f":{cls.DB_PASSWORD}" if cls.DB_PASSWORD else ""
            return f"postgresql://{cls.DB_USER}{pwd}@{cls.DB_HOST}:{cls.DB_PORT}/{cls.DB_NAME}"
        return None

    @classmethod
    def get_csv_dir(cls):
        """Resolves local CSV data package directory across different execution contexts."""
        candidates = [
            Path.cwd() / "data" / "csv_data",
            Path.cwd() / "04_Dashboard" / "data" / "csv_data",
            Path(__file__).parent / "data" / "csv_data",
            Path(__file__).parent.parent / "data" / "csv_data",
            Path(__file__).parent.parent / "04_Dashboard" / "data" / "csv_data"
        ]
        for candidate in candidates:
            if candidate.exists() and (candidate / "financial_statements").exists():
                return candidate.resolve()
        return None
