"""
Test Suite: Boundary and Edge Cases
Purpose: Test extreme boundary conditions and edge cases
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from PIL import Image
import numpy as np


# Test: Extreme input values
class TestExtremeInputValues:
    """Test extreme input values and boundary conditions"""
    
    def test_empty_string_text(self, tmp_path):
        """TC131: Verify handling of empty string text"""
        import text_overlay
        
        img = Image.new('RGB', (400, 600), color=(128, 128, 128))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = text_overlay.add_text_to_image(str(input_path), "")
        assert result is not None, "Empty text should not crash"
    
    def test_very_long_text(self, tmp_path):
        """TC132: Verify handling of very long text (1000+ chars)"""
        import text_overlay
        
        img = Image.new('RGB', (800, 800), color=(128, 128, 128))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        long_text = "Word " * 300  # 1500 characters
        result = text_overlay.add_text_to_image(str(input_path), long_text)
        
        assert result is not None, "Very long text should be handled"
    
    def test_unicode_emojis(self, tmp_path):
        """TC133: Verify handling of emoji characters"""
        import text_overlay
        
        img = Image.new('RGB', (400, 600), color=(128, 128, 128))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        emoji_text = "Hello 🎉🎊🎈 World!"
        result = text_overlay.add_text_to_image(str(input_path), emoji_text)
        
        assert result is not None, "Emojis should be handled"
    
    def test_special_characters_all(self, tmp_path):
        """TC134: Verify handling of special characters"""
        import text_overlay
        
        img = Image.new('RGB', (400, 600), color=(128, 128, 128))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        special_chars = "!@#$%^&*()_+-=[]{}|;':\",./<>?\\`~"
        result = text_overlay.add_text_to_image(str(input_path), special_chars)
        
        assert result is not None, "Special characters should be handled"


# Test: Image size boundaries
class TestImageSizeBoundaries:
    """Test image size boundaries"""
    
    def test_minimum_image_size(self, tmp_path):
        """TC135: Verify handling of 1x1 pixel image"""
        import photo_styles
        
        img = Image.new('RGB', (1, 1), color=(128, 128, 128))
        input_path = tmp_path / "tiny.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), 'bw')
        assert result.size == (1, 1), "1x1 image should remain 1x1"
    
    def test_very_wide_image(self, tmp_path):
        """TC136: Verify handling of very wide image"""
        import photo_styles
        
        img = Image.new('RGB', (5000, 100), color=(128, 128, 128))
        input_path = tmp_path / "wide.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), 'sepia')
        assert result.size == (5000, 100), "Wide image dimensions should be preserved"
    
    def test_very_tall_image(self, tmp_path):
        """TC137: Verify handling of very tall image"""
        import photo_styles
        
        img = Image.new('RGB', (100, 5000), color=(128, 128, 128))
        input_path = tmp_path / "tall.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), 'vintage')
        assert result.size == (100, 5000), "Tall image dimensions should be preserved"
    
    def test_non_standard_aspect_ratios(self, tmp_path):
        """TC138: Verify handling of various aspect ratios"""
        import photo_styles
        
        sizes = [(100, 300), (300, 100), (200, 200), (150, 100), (100, 150)]
        
        for width, height in sizes:
            img = Image.new('RGB', (width, height), color=(128, 128, 128))
            input_path = tmp_path / f"img_{width}x{height}.jpg"
            img.save(input_path)
            
            result = photo_styles.apply_style(str(input_path), 'bright')
            assert result.size == (width, height), f"Size {width}x{height} should be preserved"


# Test: Color boundaries
class TestColorBoundaries:
    """Test color value boundaries"""
    
    def test_pure_black_image(self, tmp_path):
        """TC139: Verify handling of pure black image"""
        import photo_styles
        
        img = Image.new('RGB', (100, 100), color=(0, 0, 0))
        input_path = tmp_path / "black.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), 'bw')
        arr = np.array(result)
        
        # Should remain black
        assert np.all(arr == 0), "Pure black should remain black in B&W"
    
    def test_pure_white_image(self, tmp_path):
        """TC140: Verify handling of pure white image"""
        import photo_styles
        
        img = Image.new('RGB', (100, 100), color=(255, 255, 255))
        input_path = tmp_path / "white.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), 'bw')
        arr = np.array(result)
        
        # Should remain white
        assert np.all(arr == 255), "Pure white should remain white in B&W"
    
    def test_pure_red_image(self, tmp_path):
        """TC141: Verify handling of pure red image"""
        import photo_styles
        
        img = Image.new('RGB', (100, 100), color=(255, 0, 0))
        input_path = tmp_path / "red.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), 'bw')
        arr = np.array(result)
        
        # Red should convert to gray (not pure black or white)
        assert np.any(arr > 0), "Red should not be completely black"
        assert np.any(arr < 255), "Red should not be completely white"
    
    def test_extreme_rgb_values(self, tmp_path):
        """TC142: Verify handling of extreme RGB combinations"""
        import photo_styles
        
        colors = [
            (255, 0, 0),    # Pure red
            (0, 255, 0),    # Pure green
            (0, 0, 255),    # Pure blue
            (255, 255, 0),  # Yellow
            (255, 0, 255),  # Magenta
            (0, 255, 255),  # Cyan
        ]
        
        for i, color in enumerate(colors):
            img = Image.new('RGB', (50, 50), color=color)
            input_path = tmp_path / f"color_{i}.jpg"
            img.save(input_path)
            
            result = photo_styles.apply_style(str(input_path), 'bw')
            assert result is not None, f"Color {color} should be handled"


# Test: State boundary values
class TestStateBoundaryValues:
    """Test state management boundary values"""
    
    def test_zero_user_id(self):
        """TC143: Verify handling of user_id = 0"""
        import states
        
        try:
            data = states.get_user_data(0)
            assert data is not None, "User ID 0 should work"
            assert data['state'] == states.STATE_START
        finally:
            if 0 in states.user_data:
                del states.user_data[0]
    
    def test_negative_user_id(self):
        """TC144: Verify handling of negative user_id"""
        import states
        
        try:
            data = states.get_user_data(-1)
            assert data is not None, "Negative user ID should work"
        finally:
            if -1 in states.user_data:
                del states.user_data[-1]
    
    def test_very_large_user_id(self):
        """TC145: Verify handling of very large user_id"""
        import states
        
        large_id = 999999999999999999
        
        try:
            data = states.get_user_data(large_id)
            assert data is not None, "Large user ID should work"
        finally:
            if large_id in states.user_data:
                del states.user_data[large_id]


# Test: File path edge cases
class TestFilePathEdgeCases:
    """Test file path edge cases"""
    
    def test_path_with_spaces(self, tmp_path):
        """TC146: Verify handling of paths with spaces"""
        import photo_styles
        
        # Create directory with spaces
        dir_with_spaces = tmp_path / "folder with spaces"
        dir_with_spaces.mkdir()
        
        img = Image.new('RGB', (100, 100))
        input_path = dir_with_spaces / "image with spaces.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), 'bw')
        assert result is not None, "Paths with spaces should work"
    
    def test_path_with_unicode(self, tmp_path):
        """TC147: Verify handling of paths with unicode characters"""
        import photo_styles
        
        # Create directory with unicode
        dir_unicode = tmp_path / "папка"
        dir_unicode.mkdir()
        
        img = Image.new('RGB', (100, 100))
        input_path = dir_unicode / "изображение.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), 'bw')
        assert result is not None, "Unicode paths should work"
    
    def test_very_long_path(self, tmp_path):
        """TC148: Verify handling of very long paths"""
        import photo_styles
        
        # Create nested directories
        current = tmp_path
        for i in range(10):
            current = current / f"subdir{i}"
            current.mkdir()
        
        img = Image.new('RGB', (100, 100))
        input_path = current / "image.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), 'bw')
        assert result is not None, "Long paths should work"


# Test: Duration boundaries
class TestDurationBoundaries:
    """Test duration formatting boundaries"""
    
    def test_zero_duration(self):
        """TC149: Verify handling of zero duration"""
        import utils
        
        result = utils.format_duration(0)
        assert result == "00:00", "Zero duration should format as 00:00"
    
    def test_one_second(self):
        """TC150: Verify handling of 1 second"""
        import utils
        
        result = utils.format_duration(1)
        assert result == "00:01", "1 second should format as 00:01"
    
    def test_59_seconds(self):
        """TC151: Verify handling of 59 seconds"""
        import utils
        
        result = utils.format_duration(59)
        assert result == "00:59", "59 seconds should format as 00:59"
    
    def test_60_seconds(self):
        """TC152: Verify handling of 60 seconds (1 minute)"""
        import utils
        
        result = utils.format_duration(60)
        assert result == "01:00", "60 seconds should format as 01:00"
    
    def test_61_seconds(self):
        """TC153: Verify handling of 61 seconds"""
        import utils
        
        result = utils.format_duration(61)
        assert result == "01:01", "61 seconds should format as 01:01"
    
    def test_very_large_duration(self):
        """TC154: Verify handling of very large duration"""
        import utils
        
        result = utils.format_duration(10000)  # 166 minutes
        assert isinstance(result, str), "Large duration should return string"
        assert len(result.split(':')) == 2, "Should have minutes and seconds"


# Test: File size boundaries
class TestFileSizeBoundaries:
    """Test file size boundary handling"""
    
    def test_empty_file(self, tmp_path):
        """TC155: Verify handling of empty file"""
        import photo_styles
        
        empty_file = tmp_path / "empty.jpg"
        empty_file.write_text("")  # Empty file
        
        with pytest.raises(Exception):
            photo_styles.apply_style(str(empty_file), 'bw')
    
    def test_very_small_file(self, tmp_path):
        """TC156: Verify handling of very small file"""
        import photo_styles
        
        small_file = tmp_path / "small.jpg"
        small_file.write_text("JFIF")  # Minimal content
        
        with pytest.raises(Exception):
            photo_styles.apply_style(str(small_file), 'bw')


# Test: Configuration boundaries
class TestConfigurationBoundaries:
    """Test configuration boundary values"""
    
    def test_max_photo_size_boundary(self):
        """TC157: Verify MAX_PHOTO_SIZE is reasonable"""
        import config
        
        # Should be between 1MB and 50MB
        assert 1024 * 1024 <= config.MAX_PHOTO_SIZE <= 50 * 1024 * 1024, \
            "MAX_PHOTO_SIZE should be reasonable"
    
    def test_max_voice_duration_boundary(self):
        """TC158: Verify MAX_VOICE_DURATION is reasonable"""
        import config
        
        # Should be between 10 seconds and 5 minutes
        assert 10 <= config.MAX_VOICE_DURATION <= 300, \
            "MAX_VOICE_DURATION should be reasonable"
    
    def test_max_text_length_boundary(self):
        """TC159: Verify MAX_TEXT_LENGTH is reasonable"""
        import config
        
        # Should be between 50 and 1000 characters
        assert 50 <= config.MAX_TEXT_LENGTH <= 1000, \
            "MAX_TEXT_LENGTH should be reasonable"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])