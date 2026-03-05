#!/usr/bin/env python
"""
Main entry point for Sentiment Analysis Service
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.service import app

if __name__ == "__main__":
    app.run(debug=True)

