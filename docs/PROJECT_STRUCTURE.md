# Project Structure Guide

## Overview

The **Sentiment Analysis Service** project is organized using a professional, scalable folder structure that separates concerns and makes the codebase easy to navigate and maintain.

## Folder Structure

```
ia-service-public/
│
├── src/                          # Main source code package
│   ├── __init__.py               # Makes src a Python package
│   ├── service.py                # Flask app and REST API endpoints
│   ├── analisis.py               # Oracle database analysis functions
│   ├── analisis_postgresql.py    # PostgreSQL database analysis functions
│   └── trends.py                 # Google Trends analysis functions
│
├── config/                       # Configuration management
│   ├── __init__.py               # Makes config a Python package
│   ├── config.py                 # Configuration classes (Dev, Prod)
│   └── .env.example              # Template for environment variables
│
├── docs/                         # Project documentation
│   ├── README.md                 # Documentation index
│   ├── API_DOCUMENTATION.md      # API endpoints (when created)
│   ├── SETUP_GUIDE.md            # Installation steps (when created)
│   └── SECURITY.md               # Security guidelines (when created)
│
├── scripts/                      # Utility and automation scripts
│   └── setup.sh                  # Automated project setup script
│
├── tests/                        # Unit and integration tests
│   └── __init__.py               # Makes tests a Python package
│
├── __main__.py                   # Application entry point
│                                 # Run with: python __main__.py
│
├── requirements.txt              # Python dependencies
├── .gitignore                    # Git ignore patterns
├── .env                          # ⚠️ LOCAL ONLY - Never commit
│                                 #    (Contains your actual API keys)
│
├── LICENSE                       # MIT License with your name
└── README.md                     # Main project documentation
```

## Folder Descriptions

### `src/` - Source Code Package

Contains all application logic and business logic code.

**Files:**
- **service.py**: Flask application with REST API endpoints. This is the main entry point for the API.
- **analisis.py**: Functions for sentiment analysis using Oracle database
- **analisis_postgresql.py**: Functions for sentiment analysis using PostgreSQL database
- **trends.py**: Functions for Google Trends analysis

**Usage:** All imports from src should use relative imports:
```python
from src.analisis_postgresql import startTwitterAnalysis
from src.trends import getTrendsData
```

### `config/` - Configuration Package

Manages all configuration and environment variables.

**Files:**
- **config.py**: Contains Config classes (Development, Production, Base)
  - Loads environment variables using python-dotenv
  - Provides centralized configuration management
  
- **.env.example**: Template showing required environment variables
  - Never contains real credentials
  - Used by developers to set up their `.env` file

**Usage:**
```python
from config.config import Config

# Access configuration
database_url = Config.DATABASE_URL
api_key = Config.TWITTER_BEARER_TOKEN
```

### `docs/` - Documentation

All project documentation organized by topic.

**Current Files:**
- **README.md**: Documentation index and quick links

**Future Files (can be created):**
- **API_DOCUMENTATION.md**: Detailed API endpoints and usage
- **SETUP_GUIDE.md**: Step-by-step installation instructions
- **SECURITY.md**: Security best practices and configuration

### `scripts/` - Automation Scripts

Utility scripts to automate common tasks.

**Files:**
- **setup.sh**: Automated setup script for quick project initialization

### `tests/` - Unit & Integration Tests

Test files for the project.

**Current:**
- Empty but ready for tests

**Future:** Add unit tests and integration tests here
```python
tests/
├── test_service.py
├── test_analisis.py
├── test_trends.py
└── conftest.py
```

### Root Level Files

**`__main__.py`**
- Entry point for running the application
- Simplifies startup: `python __main__.py`
- Handles path setup for imports

**`requirements.txt`**
- Python package dependencies
- Install with: `pip install -r requirements.txt`

**`.gitignore`**
- Tells git which files to ignore
- Includes: `.env`, `__pycache__`, `.idea`, etc.

**`.env`** (Local only, never commit)
- Your actual API keys and credentials
- Must be created from `.env.example`
- Never include in version control

**`LICENSE`**
- MIT License with your copyright
- Protects your intellectual property

**`README.md`**
- Main project documentation
- Setup instructions, API docs, etc.

## Import Structure

### Importing from config:
```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.config import Config

database_url = Config.DATABASE_URL
```

### Importing between src modules:
```python
# Inside src/service.py
from src.analisis_postgresql import startTwitterAnalysis
from src.trends import getTrendsData
```

### Importing in scripts:
```python
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.config import Config
from src.service import app
```

## How to Add New Files

### Adding a new analysis module:
1. Create file in `src/` folder: `src/new_analysis.py`
2. Import in `src/service.py` if needed
3. Add imports in `src/__init__.py` for public API

### Adding documentation:
1. Create markdown file in `docs/` folder
2. Link from `docs/README.md`
3. Update main `README.md` if necessary

### Adding tests:
1. Create test file in `tests/` folder: `tests/test_module.py`
2. Follow pytest naming conventions
3. Run with: `pytest`

### Adding utility scripts:
1. Create file in `scripts/` folder
2. Make executable: `chmod +x scripts/script_name.sh`
3. Document usage in README

## Best Practices

✅ **DO:**
- Keep `src/` for all business logic
- Store configuration in `config/`
- Put documentation in `docs/`
- Use relative imports with sys.path adjustments
- Keep `.env` in `.gitignore`
- Use `__init__.py` files to define package structure

❌ **DON'T:**
- Mix code, config, and docs in root
- Hardcode credentials anywhere
- Commit `.env` file
- Skip `__init__.py` files in packages
- Store test files outside `tests/`
- Put dependencies outside `requirements.txt`

## Project Growth

As your project grows, you can expand the structure:

```
ia-service-public/
├── src/
│   ├── api/                    # API routes
│   │   ├── endpoints.py
│   │   └── responses.py
│   ├── services/               # Business logic
│   │   ├── sentiment.py
│   │   └── trends.py
│   ├── models/                 # Data models
│   │   └── results.py
│   └── utils/                  # Utilities
│       ├── helpers.py
│       └── decorators.py
├── config/
├── docs/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
└── scripts/
```

## Summary

This folder structure provides:

✨ **Clear Organization** - Easy to find code
✨ **Scalability** - Grows with your project
✨ **Maintainability** - Follows industry standards
✨ **Professionalism** - Looks polished for interviews/employers
✨ **Security** - Keeps credentials safe with .env pattern
✨ **Collaboration** - Others can understand structure easily

