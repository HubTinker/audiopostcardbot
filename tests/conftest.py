"""
Pytest Configuration
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Pytest configuration
import pytest


def pytest_configure(config):
    """Configure pytest"""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )


@pytest.fixture(scope="session")
def temp_dir(tmp_path_factory):
    """Create a temporary directory for tests"""
    return tmp_path_factory.mktemp("audiopostcardbot_tests")


@pytest.fixture(autouse=True)
def cleanup_user_data():
    """Clean up user data before and after each test"""
    import states
    
    # Clean up before test
    states.user_data.clear()
    
    yield
    
    # Clean up after test
    states.user_data.clear()