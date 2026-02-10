"""
Test Suite: Configuration Module (config.py)
Purpose: Validate configuration constants and environment setup
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

# Test: Import configuration constants
class TestConfigConstants:
    """Test configuration constants are properly defined"""
    
    def test_import_config(self):
        """TC001: Verify config module can be imported"""
        try:
            import config
            assert True
        except ImportError as e:
            pytest.fail(f"Failed to import config: {e}")
    
    def test_directories_exist(self):
        """TC002: Verify temp and output directories exist after import"""
        import config
        assert os.path.exists(config.TEMP_DIR), f"Temp directory {config.TEMP_DIR} does not exist"
        assert os.path.exists(config.OUTPUT_DIR), f"Output directory {config.OUTPUT_DIR} does not exist"
    
    def test_video_formats_defined(self):
        """TC003: Verify VIDEO_FORMATS dictionary has expected formats"""
        import config
        expected_formats = ['stories', 'square', 'landscape']
        for fmt in expected_formats:
            assert fmt in config.VIDEO_FORMATS, f"Format '{fmt}' not found in VIDEO_FORMATS"
    
    def test_video_format_dimensions(self):
        """TC004: Verify video format dimensions are valid tuples"""
        import config
        for name, dimensions in config.VIDEO_FORMATS.items():
            assert isinstance(dimensions, tuple), f"Format '{name}' dimensions should be a tuple"
            assert len(dimensions) == 2, f"Format '{name}' should have width and height"
            assert all(isinstance(d, int) and d > 0 for d in dimensions), \
                f"Format '{name}' dimensions should be positive integers"
    
    def test_photo_styles_defined(self):
        """TC005: Verify PHOTO_STYLES dictionary has expected styles"""
        import config
        expected_styles = ['original', 'bw', 'sepia', 'vintage', 'bright']
        for style in expected_styles:
            assert style in config.PHOTO_STYLES, f"Style '{style}' not found in PHOTO_STYLES"
    
    def test_limits_are_positive(self):
        """TC006: Verify all limit constants are positive"""
        import config
        assert config.MAX_PHOTO_SIZE > 0, "MAX_PHOTO_SIZE should be positive"
        assert config.MAX_VOICE_DURATION > 0, "MAX_VOICE_DURATION should be positive"
        assert config.MAX_TEXT_LENGTH > 0, "MAX_TEXT_LENGTH should be positive"
    
    def test_cleanup_interval_is_positive(self):
        """TC007: Verify cleanup interval is positive integer"""
        import config
        assert isinstance(config.CLEANUP_INTERVAL, int), "CLEANUP_INTERVAL should be an integer"
        assert config.CLEANUP_INTERVAL > 0, "CLEANUP_INTERVAL should be positive"


# Test: Environment variables
class TestEnvironmentVariables:
    """Test environment variable handling"""
    
    def test_bot_token_from_env(self):
        """TC008: Verify BOT_TOKEN is read from environment"""
        import config
        # BOT_TOKEN may be None in test environment
        assert config.BOT_TOKEN is not None or os.getenv('BOT_TOKEN') is None, \
            "BOT_TOKEN should match environment variable"
    
    def test_bot_token_format_if_set(self):
        """TC009: Verify BOT_TOKEN has valid format if set"""
        import config
        if config.BOT_TOKEN:
            # Valid token format: number:alphanumeric
            parts = config.BOT_TOKEN.split(':')
            assert len(parts) == 2, "BOT_TOKEN should have format 'number:alphanumeric'"
            assert parts[0].isdigit(), "First part of BOT_TOKEN should be numeric"
            assert len(parts[1]) > 10, "Second part of BOT_TOKEN should be reasonably long"


# Test: Edge cases and boundary values
class TestConfigEdgeCases:
    """Test edge cases and boundary values"""
    
    def test_video_format_stories_is_vertical(self):
        """TC010: Verify stories format is vertical (9:16)"""
        import config
        width, height = config.VIDEO_FORMATS['stories']
        assert height > width, "Stories format should be vertical (height > width)"
        assert height / width == pytest.approx(16/9, rel=0.01), \
            "Stories aspect ratio should be 9:16"
    
    def test_video_format_square_is_equal(self):
        """TC011: Verify square format has equal dimensions"""
        import config
        width, height = config.VIDEO_FORMATS['square']
        assert width == height, "Square format should have equal width and height"
    
    def test_video_format_landscape_is_horizontal(self):
        """TC012: Verify landscape format is horizontal (16:9)"""
        import config
        width, height = config.VIDEO_FORMATS['landscape']
        assert width > height, "Landscape format should be horizontal (width > height)"
        assert width / height == pytest.approx(16/9, rel=0.01), \
            "Landscape aspect ratio should be 16:9"
    
    def test_max_photo_size_is_reasonable(self):
        """TC013: Verify MAX_PHOTO_SIZE is reasonable (10MB default)"""
        import config
        # 10MB = 10,485,760 bytes
        assert config.MAX_PHOTO_SIZE <= 50 * 1024 * 1024, \
            "MAX_PHOTO_SIZE should not exceed 50MB"
        assert config.MAX_PHOTO_SIZE >= 1 * 1024 * 1024, \
            "MAX_PHOTO_SIZE should be at least 1MB"
    
    def test_max_voice_duration_is_reasonable(self):
        """TC014: Verify MAX_VOICE_DURATION is reasonable (60 seconds default)"""
        import config
        assert config.MAX_VOICE_DURATION <= 300, \
            "MAX_VOICE_DURATION should not exceed 5 minutes"
        assert config.MAX_VOICE_DURATION >= 10, \
            "MAX_VOICE_DURATION should be at least 10 seconds"
    
    def test_max_text_length_is_reasonable(self):
        """TC015: Verify MAX_TEXT_LENGTH is reasonable (200 characters default)"""
        import config
        assert config.MAX_TEXT_LENGTH <= 1000, \
            "MAX_TEXT_LENGTH should not exceed 1000 characters"
        assert config.MAX_TEXT_LENGTH >= 50, \
            "MAX_TEXT_LENGTH should be at least 50 characters"


# Test: Text positions
class TestTextPositions:
    """Test text position options"""
    
    def test_text_positions_defined(self):
        """TC016: Verify TEXT_POSITIONS dictionary exists"""
        import config
        assert hasattr(config, 'TEXT_POSITIONS'), "TEXT_POSITIONS should be defined"
    
    def test_text_positions_have_center_and_bottom(self):
        """TC017: Verify text positions include center and bottom"""
        import config
        assert 'center' in config.TEXT_POSITIONS, "TEXT_POSITIONS should include 'center'"
        assert 'bottom' in config.TEXT_POSITIONS, "TEXT_POSITIONS should include 'bottom'"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])