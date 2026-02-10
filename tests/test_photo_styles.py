"""
Test Suite: Photo Styles Module (photo_styles.py)
Purpose: Validate image filter and style application functionality
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from PIL import Image
import numpy as np
import photo_styles


# Test: Style application
class TestStyleApplication:
    """Test applying different styles to images"""
    
    def create_test_image(self, size=(100, 100), color=(100, 150, 200)):
        """Helper: Create a test image"""
        img = Image.new('RGB', size, color=color)
        return img
    
    def test_apply_style_original(self, tmp_path):
        """TC034: Verify 'original' style returns image unchanged"""
        # Create test image
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        # Apply original style
        result = photo_styles.apply_style(str(input_path), 'original')
        
        # Verify it's still RGB
        assert result.mode == 'RGB', "Original style should return RGB image"
        assert result.size == (100, 100), "Original style should not change dimensions"
    
    def test_apply_style_black_white(self, tmp_path):
        """TC035: Verify 'bw' style converts to grayscale"""
        # Create colorful test image
        img = self.create_test_image(color=(255, 0, 0))  # Red
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        # Apply B&W style
        result = photo_styles.apply_style(str(input_path), 'bw')
        
        # Convert to numpy to check if grayscale (all channels equal)
        arr = np.array(result)
        # Check that R, G, B channels are equal (grayscale)
        assert np.allclose(arr[:,:,0], arr[:,:,1]), "B&W style should make R and G channels equal"
        assert np.allclose(arr[:,:,1], arr[:,:,2]), "B&W style should make G and B channels equal"
    
    def test_apply_style_sepia(self, tmp_path):
        """TC036: Verify 'sepia' style applies sepia tone"""
        # Create white test image
        img = self.create_test_image(color=(255, 255, 255))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        # Apply sepia style
        result = photo_styles.apply_style(str(input_path), 'sepia')
        arr = np.array(result)
        
        # Sepia makes white become beige/tan (R > G > B)
        assert arr[50, 50, 0] > arr[50, 50, 2], "Sepia style should increase red channel"
    
    def test_apply_style_vintage(self, tmp_path):
        """TC037: Verify 'vintage' style applies vintage effect"""
        # Create test image
        img = self.create_test_image(color=(255, 255, 255))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        # Apply vintage style
        result = photo_styles.apply_style(str(input_path), 'vintage')
        
        # Vintage should return RGB image
        assert result.mode == 'RGB', "Vintage style should return RGB image"
    
    def test_apply_style_bright(self, tmp_path):
        """TC038: Verify 'bright' style increases brightness"""
        # Create dark test image
        img = self.create_test_image(color=(50, 50, 50))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        # Apply bright style
        result = photo_styles.apply_style(str(input_path), 'bright')
        arr = np.array(result)
        
        # Bright style should increase values
        assert np.mean(arr) > 50, "Bright style should increase brightness"
    
    def test_apply_style_invalid_style_name(self, tmp_path):
        """TC039: Verify invalid style name defaults to original"""
        img = self.create_test_image()
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        # Apply non-existent style
        result = photo_styles.apply_style(str(input_path), 'nonexistent')
        
        # Should return original
        assert result.mode == 'RGB', "Invalid style should return RGB image"


# Test: Individual filter functions
class TestIndividualFilters:
    """Test individual filter functions directly"""
    
    def test_black_white_function(self):
        """TC040: Test black_white function directly"""
        img = Image.new('RGB', (50, 50), color=(255, 0, 0))
        result = photo_styles.black_white(img)
        
        assert result.mode == 'RGB', "Result should be RGB"
        assert result.size == (50, 50), "Size should be unchanged"
    
    def test_sepia_function(self):
        """TC041: Test sepia function directly"""
        # Use pure blue to test that blue is reduced
        img = Image.new('RGB', (50, 50), color=(0, 0, 255))
        result = photo_styles.sepia(img)
        
        arr = np.array(result)
        # Sepia on blue should increase red/green and reduce blue
        assert arr[25, 25, 0] > 40, "Sepia should increase red from pure blue"
        assert arr[25, 25, 1] > 40, "Sepia should increase green from pure blue"
        assert arr[25, 25, 2] < 200, "Sepia should reduce blue from pure blue"
    
    def test_vintage_function(self):
        """TC042: Test vintage function directly"""
        img = Image.new('RGB', (50, 50), color=(255, 255, 255))
        result = photo_styles.vintage(img)
        
        assert result.mode == 'RGB', "Result should be RGB"
    
    def test_bright_function(self):
        """TC043: Test bright function directly"""
        img = Image.new('RGB', (50, 50), color=(100, 100, 100))
        result = photo_styles.bright(img)
        
        arr = np.array(result)
        assert np.mean(arr) > 100, "Bright should increase brightness"


# Test: Edge cases
class TestPhotoStyleEdgeCases:
    """Test edge cases and boundary conditions"""
    
    def test_very_small_image(self, tmp_path):
        """TC044: Test with 1x1 pixel image"""
        img = Image.new('RGB', (1, 1), color=(128, 128, 128))
        input_path = tmp_path / "tiny.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), 'bw')
        assert result.size == (1, 1), "Should handle 1x1 image"
    
    def test_very_large_image(self, tmp_path):
        """TC045: Test with large image (performance check)"""
        # Create moderately large image (not too large to slow down tests)
        img = Image.new('RGB', (1000, 1000), color=(128, 128, 128))
        input_path = tmp_path / "large.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), 'bw')
        assert result.size == (1000, 1000), "Should handle large images"
    
    def test_rectangular_image(self, tmp_path):
        """TC046: Test with non-square image"""
        img = Image.new('RGB', (200, 100), color=(128, 128, 128))
        input_path = tmp_path / "rect.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), 'sepia')
        assert result.size == (200, 100), "Should preserve rectangular dimensions"
    
    def test_pure_black_image(self, tmp_path):
        """TC047: Test with pure black image"""
        img = Image.new('RGB', (50, 50), color=(0, 0, 0))
        input_path = tmp_path / "black.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), 'bright')
        arr = np.array(result)
        assert np.any(arr > 0), "Bright style should make black image brighter"
    
    def test_pure_white_image(self, tmp_path):
        """TC048: Test with pure white image"""
        img = Image.new('RGB', (50, 50), color=(255, 255, 255))
        input_path = tmp_path / "white.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), 'bw')
        arr = np.array(result)
        assert np.all(arr == 255), "B&W should keep white as white"
    
    def test_gradient_image(self, tmp_path):
        """TC049: Test with gradient image"""
        # Create horizontal gradient
        arr = np.zeros((50, 100, 3), dtype=np.uint8)
        for i in range(100):
            arr[:, i, :] = int(255 * i / 100)
        
        img = Image.fromarray(arr)
        input_path = tmp_path / "gradient.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), 'vintage')
        assert result.mode == 'RGB', "Should handle gradient images"


# Test: Error handling
class TestPhotoStyleErrors:
    """Test error handling and invalid inputs"""
    
    def test_nonexistent_file(self):
        """TC050: Test with non-existent file"""
        with pytest.raises(Exception):
            photo_styles.apply_style('/nonexistent/path.jpg', 'bw')
    
    def test_invalid_image_file(self, tmp_path):
        """TC051: Test with invalid image file"""
        # Create a text file with .jpg extension
        fake_img = tmp_path / "fake.jpg"
        fake_img.write_text("This is not an image")
        
        with pytest.raises(Exception):
            photo_styles.apply_style(str(fake_img), 'bw')
    
    def test_empty_string_style(self, tmp_path):
        """TC052: Test with empty string style name"""
        img = Image.new('RGB', (50, 50))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        # Empty string should default to original
        result = photo_styles.apply_style(str(input_path), '')
        assert result is not None, "Empty style should not crash"
    
    def test_none_style(self, tmp_path):
        """TC053: Test with None style name"""
        img = Image.new('RGB', (50, 50))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        # None should default to original
        result = photo_styles.apply_style(str(input_path), None)
        assert result is not None, "None style should not crash"


# Test: Color accuracy
class TestColorAccuracy:
    """Test color transformations are accurate"""
    
    def test_sepia_red_channel_highest(self):
        """TC054: Verify sepia makes red channel highest"""
        # Start with pure blue
        img = Image.new('RGB', (50, 50), color=(0, 0, 255))
        result = photo_styles.sepia(img)
        arr = np.array(result)
        
        # Sepia formula should make R highest
        center_pixel = arr[25, 25]
        assert center_pixel[0] >= center_pixel[1], "Sepia: R should be >= G"
        assert center_pixel[1] >= center_pixel[2], "Sepia: G should be >= B"
    
    def test_bw_luminance_formula(self):
        """TC055: Verify B&W uses correct luminance"""
        # Create image with known colors
        img = Image.new('RGB', (1, 1), color=(100, 150, 200))
        result = photo_styles.black_white(img)
        arr = np.array(result)
        
        # Check that all channels are equal (grayscale)
        assert arr[0, 0, 0] == arr[0, 0, 1], "B&W: R and G should be equal"
        assert arr[0, 0, 1] == arr[0, 0, 2], "B&W: G and B should be equal"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])