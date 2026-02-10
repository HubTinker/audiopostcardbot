"""
AudioPostcardBot Test Suite

Run all tests:
    python -m pytest tests/ -v

Run specific test file:
    python -m pytest tests/test_states.py -v

Run with coverage:
    python -m pytest tests/ --cov=. --cov-report=html
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))