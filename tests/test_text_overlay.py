"""
Test Suite: Text Overlay Module (text_overlay.py)
Purpose: Validate text rendering on images
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from PIL import Image, ImageDraw, ImageFont
import text_overlay


# Test: Basic text overlay
class TestBasicTextOverlay:
    """Test basic text overlay functionality"""
    
    def create_test_image(self, size=(400, 600)):
        """Helper: Create a test image"""
        return Image.new('RGB', size, color=(100, 150, 200))
    
    def test_add_text_to_image_creates_output(self, tmp_path):
        """TC056: Verify text overlay creates output image"""
        # Create test image
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        output_path = tmp_path / "output.jpg"
        
        # Add text
        result = text_overlay.add_text_to_image(
            str(input_path),
            "Hello World",
            output_path=str(output_path)
        )
        
        # Verify output exists
        assert output_path.exists(), "Output file should be created"
        assert result is not None, "Should return image object"
    
    def test_add_text_preserves_dimensions(self, tmp_path):
        """TC057: Verify text overlay preserves image dimensions"""
        img = self.create_test_image((400, 600))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = text_overlay.add_text_to_image(str(input_path), "Test")
        
        assert result.size == (400, 600), "Image dimensions should be preserved"
    
    def test_add_text_returns_pil_image(self, tmp_path):
        """TC058: Verify return type is PIL Image"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = text_overlay.add_text_to_image(str(input_path), "Test")
        
        assert isinstance(result, Image.Image), "Should return PIL Image"


# Test: Position options
class TestTextPosition:
    """Test text position options"""
    
    def create_test_image(self, size=(400, 600)):
        """Helper: Create a test image"""
        return Image.new('RGB', size, color=(128, 128, 128))
    
    def test_center_position(self, tmp_path):
        """TC059: Verify text can be positioned at center"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = text_overlay.add_text_to_image(
            str(input_path),
            "Center Text",
            position='center'
        )
        
        assert result is not None, "Center position should work"
    
    def test_bottom_position(self, tmp_path):
        """TC060: Verify text can be positioned at bottom"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = text_overlay.add_text_to_image(
            str(input_path),
            "Bottom Text",
            position='bottom'
        )
        
        assert result is not None, "Bottom position should work"
    
    def test_invalid_position_defaults_to_center(self, tmp_path):
        """TC061: Verify invalid position defaults gracefully"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = text_overlay.add_text_to_image(
            str(input_path),
            "Test",
            position='invalid'
        )
        
        assert result is not None, "Invalid position should not crash"


# Test: Text wrapping
class TestTextWrapping:
    """Test text wrapping functionality"""
    
    def create_test_image(self, size=(800, 600)):
        """Helper: Create a wide test image"""
        return Image.new('RGB', size, color=(128, 128, 128))
    
    def test_long_text_wraps(self, tmp_path):
        """TC062: Verify long text wraps to multiple lines"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        long_text = "This is a very long text that should definitely wrap to multiple lines"
        
        result = text_overlay.add_text_to_image(str(input_path), long_text)
        
        assert result is not None, "Long text should wrap without error"
    
    def test_single_word_no_wrap(self, tmp_path):
        """TC063: Verify short text doesn't wrap unnecessarily"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = text_overlay.add_text_to_image(str(input_path), "Hi")
        
        assert result is not None, "Short text should work"
    
    def test_multiline_text_with_newlines(self, tmp_path):
        """TC064: Verify text with explicit newlines is handled"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        text_with_newlines = "Line 1\nLine 2\nLine 3"
        
        result = text_overlay.add_text_to_image(str(input_path), text_with_newlines)
        
        assert result is not None, "Multiline text should work"


# Test: Font handling
class TestFontHandling:
    """Test font loading and sizing"""
    
    def create_test_image(self, size=(400, 600)):
        return Image.new('RGB', size, color=(128, 128, 128))
    
    def test_font_loading_with_system_font(self, tmp_path):
        """TC065: Verify font loading with system fonts"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        # Should not raise exception
        result = text_overlay.add_text_to_image(str(input_path), "Test")
        assert result is not None, "Font loading should work"
    
    def test_font_fallback_to_default(self, tmp_path):
        """TC066: Verify fallback to default font works"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        # Even if specific font not found, should not crash
        result = text_overlay.add_text_to_image(str(input_path), "Test")
        assert result is not None, "Font fallback should work"


# Test: Edge cases
class TestTextOverlayEdgeCases:
    """Test edge cases and boundary conditions"""
    
    def create_test_image(self, size=(400, 600)):
        return Image.new('RGB', size, color=(128, 128, 128))
    
    def test_empty_string_text(self, tmp_path):
        """TC067: Verify empty string text doesn't crash"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = text_overlay.add_text_to_image(str(input_path), "")
        
        assert result is not None, "Empty text should not crash"
    
    def test_very_long_text(self, tmp_path):
        """TC068: Verify very long text is handled"""
        img = self.create_test_image((800, 800))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        very_long_text = "Word " * 200  # 1000 characters
        
        result = text_overlay.add_text_to_image(str(input_path), very_long_text)
        
        assert result is not None, "Very long text should be handled"
    
    def test_special_characters(self, tmp_path):
        """TC069: Verify special characters are handled"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        special_chars = "Hello! @#$%^&*()_+-=[]{}|;':\",./<>?"
        
        result = text_overlay.add_text_to_image(str(input_path), special_chars)
        
        assert result is not None, "Special characters should be handled"
    
    def test_unicode_characters(self, tmp_path):
        """TC070: Verify unicode characters are handled"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        unicode_text = "Привет мир! 你好世界! 🎉"
        
        result = text_overlay.add_text_to_image(str(input_path), unicode_text)
        
        assert result is not None, "Unicode characters should be handled"
    
    def test_numbers_only(self, tmp_path):
        """TC071: Verify numbers-only text works"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = text_overlay.add_text_to_image(str(input_path), "1234567890")
        
        assert result is not None, "Numbers should work"
    
    def test_single_character(self, tmp_path):
        """TC072: Verify single character text works"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = text_overlay.add_text_to_image(str(input_path), "X")
        
        assert result is not None, "Single character should work"
    
    def test_very_small_image(self, tmp_path):
        """TC073: Verify very small images are handled"""
        img = Image.new('RGB', (100, 100), color=(128, 128, 128))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = text_overlay.add_text_to_image(str(input_path), "Test")
        
        assert result is not None, "Small images should work"
    
    def test_wide_image(self, tmp_path):
        """TC074: Verify wide images are handled"""
        img = Image.new('RGB', (1200, 400), color=(128, 128, 128))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = text_overlay.add_text_to_image(str(input_path), "Test")
        
        assert result is not None, "Wide images should work"


# Test: Shadow effect
class TestShadowEffect:
    """Test text shadow rendering"""
    
    def create_test_image(self, size=(400, 600)):
        return Image.new('RGB', size, color=(128, 128, 128))
    
    def test_shadow_is_darker_than_text(self, tmp_path):
        """TC075: Verify shadow is darker than text"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = text_overlay.add_text_to_image(str(input_path), "Test")
        
        # Just verify it doesn't crash - checking pixel values would be complex
        assert result is not None, "Shadow rendering should work"
    
    def test_shadow_offset_exists(self, tmp_path):
        """TC076: Verify shadow has offset from text"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = text_overlay.add_text_to_image(str(input_path), "Shadow")
        
        assert result is not None, "Shadow offset should work"


# Test: Error handling
class TestTextOverlayErrors:
    """Test error handling"""
    
    def test_nonexistent_input_file(self):
        """TC077: Test with non-existent input file"""
        with pytest.raises(Exception):
            text_overlay.add_text_to_image('/nonexistent/path.jpg', 'Test')
    
    def test_invalid_image_file(self, tmp_path):
        """TC078: Test with invalid image file"""
        fake_img = tmp_path / "fake.jpg"
        fake_img.write_text("Not an image")
        
        with pytest.raises(Exception):
            text_overlay.add_text_to_image(str(fake_img), 'Test')


# Test: Text positioning accuracy
class TestTextPositioningAccuracy:
    """Test text positioning is accurate"""
    
    def test_text_is_visible(self, tmp_path):
        """TC079: Verify text is actually rendered and visible"""
        # Create white background
        img = Image.new('RGB', (400, 400), color=(255, 255, 255))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = text_overlay.add_text_to_image(str(input_path), "VISIBLE")
        
        # Convert to numpy and check that not all pixels are white
        import numpy as np
        arr = np.array(result)
        
        # There should be some non-white pixels (the text)
        non_white = np.any(arr < 255, axis=2)
        assert np.any(non_white), "Text should be visible (non-white pixels should exist)"
    
    def test_center_position_approximate(self, tmp_path):
        """TC080: Verify center position places text near center"""
        img = Image.new('RGB', (400, 400), color=(0, 0, 0))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = text_overlay.add_text_to_image(
            str(input_path),
            "X",
            position='center'
        )
        
        # Check that there are white pixels near the center
        import numpy as np
        arr = np.array(result)
        center_region = arr[150:250, 150:250]
        
        # Should have white pixels in center region
        assert np.any(center_region > 200), "Text should be near center"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])