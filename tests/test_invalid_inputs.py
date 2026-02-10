"""
Test Suite: Invalid Input Handling
Purpose: Test handling of invalid, malformed, and malicious inputs
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from PIL import Image


# Test: Invalid file types
class TestInvalidFileTypes:
    """Test handling of invalid file types"""
    
    def test_text_file_as_image(self, tmp_path):
        """TC160: Verify handling of text file passed as image"""
        import photo_styles
        
        fake_image = tmp_path / "fake.jpg"
        fake_image.write_text("This is not an image file")
        
        with pytest.raises(Exception):
            photo_styles.apply_style(str(fake_image), 'bw')
    
    def test_binary_file_as_image(self, tmp_path):
        """TC161: Verify handling of binary file passed as image"""
        import photo_styles
        
        fake_image = tmp_path / "fake.jpg"
        fake_image.write_bytes(b'\x00\x01\x02\x03\xff\xfe')
        
        with pytest.raises(Exception):
            photo_styles.apply_style(str(fake_image), 'bw')
    
    def test_corrupted_jpeg(self, tmp_path):
        """TC162: Verify handling of corrupted JPEG"""
        import photo_styles
        
        corrupted = tmp_path / "corrupted.jpg"
        # Valid JPEG header but corrupted content
        corrupted.write_bytes(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x00\x00\x00invalid')
        
        with pytest.raises(Exception):
            photo_styles.apply_style(str(corrupted), 'bw')
    
    def test_wrong_extension(self, tmp_path):
        """TC163: Verify handling of PNG file with .jpg extension"""
        import photo_styles
        
        # Create actual PNG but save with .jpg extension
        img = Image.new('RGB', (100, 100))
        wrong_ext = tmp_path / "wrong.jpg"
        img.save(wrong_ext, format='PNG')
        
        # Should still work (PIL detects format)
        result = photo_styles.apply_style(str(wrong_ext), 'bw')
        assert result is not None, "Wrong extension should not crash"


# Test: Invalid style names
class TestInvalidStyleNames:
    """Test handling of invalid style names"""
    
    def test_none_style(self, tmp_path):
        """TC164: Verify handling of None style name"""
        import photo_styles
        
        img = Image.new('RGB', (100, 100))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), None)
        assert result is not None, "None style should default to original"
    
    def test_empty_string_style(self, tmp_path):
        """TC165: Verify handling of empty string style"""
        import photo_styles
        
        img = Image.new('RGB', (100, 100))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), "")
        assert result is not None, "Empty style should default to original"
    
    def test_whitespace_style(self, tmp_path):
        """TC166: Verify handling of whitespace-only style"""
        import photo_styles
        
        img = Image.new('RGB', (100, 100))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        result = photo_styles.apply_style(str(input_path), "   ")
        assert result is not None, "Whitespace style should default to original"
    
    def test_sql_injection_style_name(self, tmp_path):
        """TC167: Verify handling of SQL injection attempt in style name"""
        import photo_styles
        
        img = Image.new('RGB', (100, 100))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        malicious = "'; DROP TABLE users; --"
        result = photo_styles.apply_style(str(input_path), malicious)
        assert result is not None, "SQL injection in style should not crash"
    
    def test_path_traversal_style_name(self, tmp_path):
        """TC168: Verify handling of path traversal in style name"""
        import photo_styles
        
        img = Image.new('RGB', (100, 100))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        malicious = "../../../etc/passwd"
        result = photo_styles.apply_style(str(input_path), malicious)
        assert result is not None, "Path traversal should not crash"


# Test: Invalid text inputs
class TestInvalidTextInputs:
    """Test handling of invalid text inputs"""
    
    def test_none_text(self, tmp_path):
        """TC169: Verify handling of None text"""
        import text_overlay
        
        img = Image.new('RGB', (400, 600))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        # Should handle None gracefully
        try:
            result = text_overlay.add_text_to_image(str(input_path), None)
            assert result is not None
        except (TypeError, AttributeError):
            pass  # Also acceptable to raise error
    
    def test_integer_text(self, tmp_path):
        """TC170: Verify handling of integer as text"""
        import text_overlay
        
        img = Image.new('RGB', (400, 600))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        try:
            result = text_overlay.add_text_to_image(str(input_path), 12345)
            # If it doesn't crash, that's fine
        except (TypeError, AttributeError):
            pass  # Expected to raise error
    
    def test_list_text(self, tmp_path):
        """TC171: Verify handling of list as text"""
        import text_overlay
        
        img = Image.new('RGB', (400, 600))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        try:
            result = text_overlay.add_text_to_image(str(input_path), ["a", "b", "c"])
        except (TypeError, AttributeError):
            pass  # Expected
    
    def test_html_in_text(self, tmp_path):
        """TC172: Verify handling of HTML in text"""
        import text_overlay
        
        img = Image.new('RGB', (400, 600))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        html_text = "<script>alert('XSS')</script>"
        result = text_overlay.add_text_to_image(str(input_path), html_text)
        
        assert result is not None, "HTML in text should not crash"
    
    def test_control_characters(self, tmp_path):
        """TC173: Verify handling of control characters"""
        import text_overlay
        
        img = Image.new('RGB', (400, 600))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        control_chars = "Text\x00\x01\x02\x03\x04\x05End"
        result = text_overlay.add_text_to_image(str(input_path), control_chars)
        
        assert result is not None, "Control characters should not crash"


# Test: Invalid state transitions
class TestInvalidStateTransitions:
    """Test invalid state transitions"""
    
    def test_invalid_state_value(self):
        """TC174: Verify handling of invalid state value"""
        import states
        
        test_user_id = 777777
        
        try:
            # Set invalid state
            states.set_state(test_user_id, "invalid_state_123")
            assert states.get_state(test_user_id) == "invalid_state_123"
        finally:
            if test_user_id in states.user_data:
                del states.user_data[test_user_id]
    
    def test_state_as_integer(self):
        """TC175: Verify handling of integer state"""
        import states
        
        test_user_id = 777776
        
        try:
            states.set_state(test_user_id, 123)
            assert states.get_state(test_user_id) == 123
        finally:
            if test_user_id in states.user_data:
                del states.user_data[test_user_id]


# Test: Malformed file paths
class TestMalformedFilePaths:
    """Test handling of malformed file paths"""
    
    def test_null_bytes_in_path(self):
        """TC176: Verify handling of null bytes in path"""
        import photo_styles
        
        img = Image.new('RGB', (100, 100))
        
        try:
            # Null bytes in path (security issue on some systems)
            path = "/tmp/test\x00.jpg"
            photo_styles.apply_style(path, 'bw')
        except (ValueError, TypeError):
            pass  # Expected
    
    def test_very_long_filename(self, tmp_path):
        """TC177: Verify handling of very long filename"""
        import photo_styles
        
        img = Image.new('RGB', (100, 100))
        long_name = "a" * 300 + ".jpg"
        input_path = tmp_path / long_name
        
        try:
            img.save(input_path)
            result = photo_styles.apply_style(str(input_path), 'bw')
            assert result is not None
        except OSError:
            pass  # Expected on some systems with filename length limits
    
    def test_special_chars_in_filename(self, tmp_path):
        """TC178: Verify handling of special characters in filename"""
        import photo_styles
        
        img = Image.new('RGB', (100, 100))
        
        special_names = [
            "file:name.jpg",  # Colon
            "file*name.jpg",  # Asterisk
            "file?name.jpg",  # Question mark
        ]
        
        for name in special_names:
            try:
                input_path = tmp_path / name
                img.save(input_path)
                result = photo_styles.apply_style(str(input_path), 'bw')
                assert result is not None
            except (OSError, ValueError):
                pass  # Expected on Windows


# Test: Boundary value attacks
class TestBoundaryValueAttacks:
    """Test boundary value attacks"""
    
    def test_negative_duration(self):
        """TC179: Verify handling of negative duration"""
        import utils
        
        result = utils.format_duration(-100)
        # Should handle gracefully (even if result is weird)
        assert isinstance(result, str)
    
    def test_extremely_large_duration(self):
        """TC180: Verify handling of extremely large duration"""
        import utils
        
        result = utils.format_duration(999999999)
        assert isinstance(result, str)
    
    def test_float_duration(self):
        """TC181: Verify handling of float duration"""
        import utils
        
        result = utils.format_duration(65.7)
        # Should truncate or round
        assert isinstance(result, str)
        assert len(result.split(':')) == 2


# Test: Injection attacks
class TestInjectionAttacks:
    """Test various injection attacks"""
    
    def test_command_injection_in_style(self, tmp_path):
        """TC182: Verify command injection in style name"""
        import photo_styles
        
        img = Image.new('RGB', (100, 100))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        malicious = "; rm -rf /; echo "
        result = photo_styles.apply_style(str(input_path), malicious)
        assert result is not None, "Command injection should not crash"
    
    def test_command_injection_in_text(self, tmp_path):
        """TC183: Verify command injection in text"""
        import text_overlay
        
        img = Image.new('RGB', (400, 600))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        malicious = "$(rm -rf /)"
        result = text_overlay.add_text_to_image(str(input_path), malicious)
        assert result is not None, "Command injection in text should not crash"


# Test: Resource exhaustion attempts
class TestResourceExhaustion:
    """Test resource exhaustion attempts"""
    
    def test_many_concurrent_users(self):
        """TC184: Verify handling of many concurrent users"""
        import states
        
        user_ids = range(800000, 800500)  # 500 users
        
        try:
            for uid in user_ids:
                states.get_user_data(uid)
            
            # All should exist
            for uid in user_ids:
                assert uid in states.user_data
        finally:
            for uid in user_ids:
                if uid in states.user_data:
                    del states.user_data[uid]


# Test: Type confusion
class TestTypeConfusion:
    """Test type confusion scenarios"""
    
    def test_bytes_instead_of_string_text(self, tmp_path):
        """TC185: Verify handling of bytes instead of string"""
        import text_overlay
        
        img = Image.new('RGB', (400, 600))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        try:
            result = text_overlay.add_text_to_image(str(input_path), b"bytes text")
        except (TypeError, AttributeError):
            pass  # Expected
    
    def test_dict_instead_of_string_text(self, tmp_path):
        """TC186: Verify handling of dict instead of string"""
        import text_overlay
        
        img = Image.new('RGB', (400, 600))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        try:
            result = text_overlay.add_text_to_image(str(input_path), {"key": "value"})
        except (TypeError, AttributeError):
            pass  # Expected


if __name__ == '__main__':
    pytest.main([__file__, '-v'])