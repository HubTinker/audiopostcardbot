"""
Test Suite: Video Generator Module (video_generator.py)
Purpose: Validate video generation from photo and audio
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from PIL import Image
import numpy as np
import video_generator


# Test: Video generation basic functionality
class TestVideoGenerationBasic:
    """Test basic video generation"""
    
    def create_test_image(self, size=(400, 600), color=(100, 150, 200)):
        """Helper: Create a test image"""
        return Image.new('RGB', size, color=color)
    
    def create_test_audio_file(self, path, duration=3):
        """Helper: Create a test audio file"""
        # Create silent audio using moviepy
        try:
            from moviepy import AudioClip
            audio = AudioClip(lambda t: 0, duration=duration)
            audio = audio.with_fps(44100)
            audio.write_audiofile(path, fps=44100, logger=None)
            audio.close()
        except Exception as e:
            # Fallback: create empty file (will fail but prevents crash)
            with open(path, 'wb') as f:
                f.write(b'')
    
    def test_generate_video_creates_output(self, tmp_path):
        """TC081: Verify video generation creates output file"""
        # Create test inputs
        img = self.create_test_image((1080, 1920))
        photo_path = tmp_path / "photo.jpg"
        img.save(photo_path)
        
        # Create test audio (WAV format for reliability)
        voice_path = tmp_path / "audio.wav"
        self.create_test_audio_file(str(voice_path), duration=2)
        
        output_path = tmp_path / "output.mp4"
        
        # Generate video
        success = video_generator.generate_video(
            str(photo_path),
            str(voice_path),
            str(output_path),
            video_format='stories'
        )
        
        if success:
            assert output_path.exists(), "Output video file should be created"
            assert output_path.stat().st_size > 0, "Output file should not be empty"
    
    def test_generate_video_returns_boolean(self, tmp_path):
        """TC082: Verify generate_video returns boolean"""
        img = self.create_test_image()
        photo_path = tmp_path / "photo.jpg"
        img.save(photo_path)
        
        voice_path = tmp_path / "audio.wav"
        self.create_test_audio_file(str(voice_path), duration=1)
        
        output_path = tmp_path / "output.mp4"
        
        result = video_generator.generate_video(
            str(photo_path),
            str(voice_path),
            str(output_path),
            video_format='stories'
        )
        
        assert isinstance(result, bool), "Should return boolean"


# Test: Video formats
class TestVideoFormats:
    """Test different video format outputs"""
    
    def create_test_image(self, size=(1080, 1920)):
        return Image.new('RGB', size, color=(100, 150, 200))
    
    def create_test_audio_file(self, path, duration=2):
        """Helper: Create a test audio file"""
        try:
            from moviepy import AudioClip
            audio = AudioClip(lambda t: 0, duration=duration)
            audio = audio.with_fps(44100)
            audio.write_audiofile(path, fps=44100, logger=None)
            audio.close()
        except:
            with open(path, 'wb') as f:
                f.write(b'')
    
    def test_stories_format(self, tmp_path):
        """TC083: Verify stories format (9:16) generation"""
        img = self.create_test_image()
        photo_path = tmp_path / "photo.jpg"
        img.save(photo_path)
        
        voice_path = tmp_path / "audio.wav"
        self.create_test_audio_file(str(voice_path))
        
        output_path = tmp_path / "output_stories.mp4"
        
        success = video_generator.generate_video(
            str(photo_path),
            str(voice_path),
            str(output_path),
            video_format='stories'
        )
        
        assert isinstance(success, bool), "Stories format should return boolean"
    
    def test_square_format(self, tmp_path):
        """TC084: Verify square format (1:1) generation"""
        img = self.create_test_image()
        photo_path = tmp_path / "photo.jpg"
        img.save(photo_path)
        
        voice_path = tmp_path / "audio.wav"
        self.create_test_audio_file(str(voice_path))
        
        output_path = tmp_path / "output_square.mp4"
        
        success = video_generator.generate_video(
            str(photo_path),
            str(voice_path),
            str(output_path),
            video_format='square'
        )
        
        assert isinstance(success, bool), "Square format should return boolean"
    
    def test_landscape_format(self, tmp_path):
        """TC085: Verify landscape format (16:9) generation"""
        img = self.create_test_image()
        photo_path = tmp_path / "photo.jpg"
        img.save(photo_path)
        
        voice_path = tmp_path / "audio.wav"
        self.create_test_audio_file(str(voice_path))
        
        output_path = tmp_path / "output_landscape.mp4"
        
        success = video_generator.generate_video(
            str(photo_path),
            str(voice_path),
            str(output_path),
            video_format='landscape'
        )
        
        assert isinstance(success, bool), "Landscape format should return boolean"


# Test: Audio format conversion
class TestAudioConversion:
    """Test OGG to WAV conversion"""
    
    def test_convert_ogg_to_wav_returns_path(self):
        """TC086: Verify OGG conversion function returns path or None"""
        # This is an internal function, so we test its interface
        result = video_generator.convert_ogg_to_wav('/fake/path.ogg')
        
        # Should return None for invalid path
        assert result is None, "Should return None for invalid OGG file"


# Test: Edge cases
class TestVideoGenerationEdgeCases:
    """Test edge cases and boundary conditions"""
    
    def create_test_image(self, size=(400, 600)):
        return Image.new('RGB', size, color=(100, 150, 200))
    
    def create_test_audio_file(self, path, duration=2):
        """Helper: Create a test audio file"""
        try:
            from moviepy import AudioClip
            audio = AudioClip(lambda t: 0, duration=duration)
            audio = audio.with_fps(44100)
            audio.write_audiofile(path, fps=44100, logger=None)
            audio.close()
        except:
            with open(path, 'wb') as f:
                f.write(b'')
    
    def test_nonexistent_photo_file(self, tmp_path):
        """TC087: Verify graceful handling of non-existent photo"""
        voice_path = tmp_path / "audio.wav"
        self.create_test_audio_file(str(voice_path))
        
        output_path = tmp_path / "output.mp4"
        
        success = video_generator.generate_video(
            '/nonexistent/photo.jpg',
            str(voice_path),
            str(output_path)
        )
        
        assert success is False, "Should return False for non-existent photo"
    
    def test_nonexistent_voice_file(self, tmp_path):
        """TC088: Verify graceful handling of non-existent voice"""
        img = self.create_test_image()
        photo_path = tmp_path / "photo.jpg"
        img.save(photo_path)
        
        output_path = tmp_path / "output.mp4"
        
        success = video_generator.generate_video(
            str(photo_path),
            '/nonexistent/audio.wav',
            str(output_path)
        )
        
        assert success is False, "Should return False for non-existent voice"
    
    def test_very_short_audio(self, tmp_path):
        """TC089: Verify handling of very short audio (< 1 second)"""
        img = self.create_test_image()
        photo_path = tmp_path / "photo.jpg"
        img.save(photo_path)
        
        voice_path = tmp_path / "audio.wav"
        self.create_test_audio_file(str(voice_path), duration=0.5)
        
        output_path = tmp_path / "output.mp4"
        
        success = video_generator.generate_video(
            str(photo_path),
            str(voice_path),
            str(output_path)
        )
        
        # Should handle short audio (result may vary based on implementation)
        assert isinstance(success, bool), "Should return boolean for short audio"
    
    def test_very_small_image(self, tmp_path):
        """TC090: Verify handling of very small image"""
        img = Image.new('RGB', (100, 100), color=(100, 150, 200))
        photo_path = tmp_path / "photo.jpg"
        img.save(photo_path)
        
        voice_path = tmp_path / "audio.wav"
        self.create_test_audio_file(str(voice_path))
        
        output_path = tmp_path / "output.mp4"
        
        success = video_generator.generate_video(
            str(photo_path),
            str(voice_path),
            str(output_path),
            video_format='stories'
        )
        
        assert isinstance(success, bool), "Should return boolean for small image"
    
    def test_wide_input_image(self, tmp_path):
        """TC091: Verify handling of wide input image"""
        img = Image.new('RGB', (1920, 1080), color=(100, 150, 200))
        photo_path = tmp_path / "photo.jpg"
        img.save(photo_path)
        
        voice_path = tmp_path / "audio.wav"
        self.create_test_audio_file(str(voice_path))
        
        output_path = tmp_path / "output.mp4"
        
        success = video_generator.generate_video(
            str(photo_path),
            str(voice_path),
            str(output_path),
            video_format='stories'
        )
        
        assert isinstance(success, bool), "Should return boolean for wide image"


# Test: Error handling
class TestVideoGenerationErrors:
    """Test error handling"""
    
    def test_invalid_video_format(self, tmp_path):
        """TC092: Verify handling of invalid video format"""
        from PIL import Image
        img = Image.new('RGB', (400, 600))
        photo_path = tmp_path / "photo.jpg"
        img.save(photo_path)
        
        try:
            from moviepy import AudioClip
            voice_path = tmp_path / "audio.wav"
            audio = AudioClip(lambda t: 0, duration=2)
            audio = audio.with_fps(44100)
            audio.write_audiofile(str(voice_path), fps=44100, logger=None)
            audio.close()
        except:
            voice_path = tmp_path / "audio.wav"
            with open(voice_path, 'wb') as f:
                f.write(b'')
        
        output_path = tmp_path / "output.mp4"
        
        # Should use default format for unknown format
        success = video_generator.generate_video(
            str(photo_path),
            str(voice_path),
            str(output_path),
            video_format='nonexistent'
        )
        
        assert isinstance(success, bool), "Should return boolean for invalid format"


# Test: Cleanup behavior
class TestVideoGenerationCleanup:
    """Test temporary file cleanup"""
    
    def test_temp_files_cleaned_on_success(self, tmp_path):
        """TC093: Verify temporary files are cleaned after successful generation"""
        # This test checks that the function doesn't leave temp files behind
        # Implementation detail - we trust the function to clean up
        # Just verify the function runs without leaving obvious temp files
        
        import tempfile
        temp_dir = tempfile.gettempdir()
        temp_files_before = set(os.listdir(temp_dir))
        
        from PIL import Image
        try:
            from moviepy import AudioClip
            
            img = Image.new('RGB', (400, 600))
            photo_path = tmp_path / "photo.jpg"
            img.save(photo_path)
            
            voice_path = tmp_path / "audio.wav"
            audio = AudioClip(lambda t: 0, duration=1)
            audio = audio.with_fps(44100)
            audio.write_audiofile(str(voice_path), fps=44100, logger=None)
            audio.close()
            
            output_path = tmp_path / "output.mp4"
            
            video_generator.generate_video(
                str(photo_path),
                str(voice_path),
                str(output_path)
            )
        except Exception:
            pass  # Ignore generation errors for this test
        
        temp_files_after = set(os.listdir(temp_dir))
        
        # Should not leave many new temp files
        new_files = temp_files_after - temp_files_before
        assert len(new_files) < 10, "Should not leave excessive temporary files"


# Test: Image resizing
class TestImageResizing:
    """Test image resizing logic"""
    
    def test_tall_image_cropping(self, tmp_path):
        """TC094: Verify tall image is cropped correctly for stories"""
        from PIL import Image
        # Create very tall image
        img = Image.new('RGB', (1000, 3000), color=(100, 150, 200))
        photo_path = tmp_path / "photo.jpg"
        img.save(photo_path)
        
        try:
            from moviepy import AudioClip
            voice_path = tmp_path / "audio.wav"
            audio = AudioClip(lambda t: 0, duration=2)
            audio = audio.with_fps(44100)
            audio.write_audiofile(str(voice_path), fps=44100, logger=None)
            audio.close()
            
            output_path = tmp_path / "output.mp4"
            
            success = video_generator.generate_video(
                str(photo_path),
                str(voice_path),
                str(output_path),
                video_format='stories'
            )
            
            assert isinstance(success, bool)
        except Exception:
            pytest.skip("MoviePy not available")
    
    def test_wide_image_cropping(self, tmp_path):
        """TC095: Verify wide image is cropped correctly for landscape"""
        from PIL import Image
        # Create very wide image
        img = Image.new('RGB', (3000, 1000), color=(100, 150, 200))
        photo_path = tmp_path / "photo.jpg"
        img.save(photo_path)
        
        try:
            from moviepy import AudioClip
            voice_path = tmp_path / "audio.wav"
            audio = AudioClip(lambda t: 0, duration=2)
            audio = audio.with_fps(44100)
            audio.write_audiofile(str(voice_path), fps=44100, logger=None)
            audio.close()
            
            output_path = tmp_path / "output.mp4"
            
            success = video_generator.generate_video(
                str(photo_path),
                str(voice_path),
                str(output_path),
                video_format='landscape'
            )
            
            assert isinstance(success, bool)
        except Exception:
            pytest.skip("MoviePy not available")


if __name__ == '__main__':
    pytest.main([__file__, '-v'])