"""
Test Suite: Integration Tests
Purpose: Test end-to-end workflows and component interactions
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from PIL import Image


# Test: End-to-end workflow
class TestEndToEndWorkflow:
    """Test complete user workflow"""
    
    def test_complete_workflow_states(self):
        """TC116: Verify all states are defined and distinct"""
        import states
        
        all_states = [
            states.STATE_START,
            states.STATE_TEXT,
            states.STATE_PHOTO,
            states.STATE_STYLE_SELECT,
            states.STATE_VOICE,
            states.STATE_TEXT_POSITION,
            states.STATE_FORMAT_SELECT,
            states.STATE_GENERATING
        ]
        
        # All states should be unique
        assert len(all_states) == len(set(all_states)), "All states should be unique"
        
        # All should be strings
        for state in all_states:
            assert isinstance(state, str), f"State {state} should be a string"
    
    def test_state_transitions(self):
        """TC117: Verify state transitions work correctly"""
        import states
        
        test_user_id = 888888
        
        try:
            # Start state
            assert states.get_state(test_user_id) == states.STATE_START
            
            # Transition to TEXT
            states.set_state(test_user_id, states.STATE_TEXT)
            assert states.get_state(test_user_id) == states.STATE_TEXT
            
            # Transition to PHOTO
            states.set_state(test_user_id, states.STATE_PHOTO)
            assert states.get_state(test_user_id) == states.STATE_PHOTO
            
            # Transition to GENERATING
            states.set_state(test_user_id, states.STATE_GENERATING)
            assert states.get_state(test_user_id) == states.STATE_GENERATING
        finally:
            if test_user_id in states.user_data:
                del states.user_data[test_user_id]
    
    def test_user_data_persistence_across_modules(self):
        """TC118: Verify user data persists correctly across operations"""
        import states
        import photo_styles
        
        test_user_id = 888887
        
        try:
            # Set up user data
            data = states.get_user_data(test_user_id)
            data['text'] = 'Hello World'
            data['style'] = 'vintage'
            data['text_position'] = 'center'
            
            # Verify data persists
            assert states.get_user_data(test_user_id)['text'] == 'Hello World'
            assert states.get_user_data(test_user_id)['style'] == 'vintage'
        finally:
            if test_user_id in states.user_data:
                del states.user_data[test_user_id]


# Test: Component integration
class TestComponentIntegration:
    """Test integration between components"""
    
    def test_photo_style_then_text_overlay(self, tmp_path):
        """TC119: Verify photo style and text overlay work together"""
        import photo_styles
        import text_overlay
        
        # Create base image
        img = Image.new('RGB', (400, 600), color=(100, 150, 200))
        base_path = tmp_path / "base.jpg"
        img.save(base_path)
        
        # Apply style
        styled_path = tmp_path / "styled.jpg"
        styled_img = photo_styles.apply_style(str(base_path), 'vintage')
        styled_img.save(styled_path)
        
        # Add text overlay
        final_path = tmp_path / "final.jpg"
        result = text_overlay.add_text_to_image(
            str(styled_path),
            "Test Text",
            output_path=str(final_path)
        )
        
        # Verify output
        assert final_path.exists(), "Final image should be created"
        assert result is not None, "Should return image object"
    
    def test_all_photo_styles_with_text(self, tmp_path):
        """TC120: Verify all photo styles work with text overlay"""
        import photo_styles
        import text_overlay
        from config import PHOTO_STYLES
        
        # Create base image
        img = Image.new('RGB', (400, 600), color=(128, 128, 128))
        base_path = tmp_path / "base.jpg"
        img.save(base_path)
        
        for style_name in PHOTO_STYLES.keys():
            # Apply style
            styled_img = photo_styles.apply_style(str(base_path), style_name)
            styled_path = tmp_path / f"styled_{style_name}.jpg"
            styled_img.save(styled_path)
            
            # Add text
            final_path = tmp_path / f"final_{style_name}.jpg"
            result = text_overlay.add_text_to_image(
                str(styled_path),
                f"Style: {style_name}",
                output_path=str(final_path)
            )
            
            assert result is not None, f"Style {style_name} should work with text"


# Test: Configuration integration
class TestConfigurationIntegration:
    """Test configuration integration"""
    
    def test_config_video_formats_match_generator(self):
        """TC121: Verify video formats in config match generator expectations"""
        from config import VIDEO_FORMATS
        
        # All formats should be tuples of two positive integers
        for name, dimensions in VIDEO_FORMATS.items():
            assert isinstance(dimensions, tuple), f"{name} should be tuple"
            assert len(dimensions) == 2, f"{name} should have 2 dimensions"
            assert all(d > 0 for d in dimensions), f"{name} dimensions should be positive"
    
    def test_config_styles_match_photo_styles(self, tmp_path):
        """TC122: Verify config styles match photo_styles module"""
        from config import PHOTO_STYLES
        import photo_styles
        
        # All styles in config should be handled by photo_styles
        for style_name in PHOTO_STYLES.keys():
            # Should not raise exception
            img = Image.new('RGB', (100, 100))
            temp_path = tmp_path / f'test_config_{style_name}.jpg'
            img.save(temp_path)
            
            # Apply style (result is a new image, original file can be closed)
            result = photo_styles.apply_style(str(temp_path), style_name)
            assert result is not None, f"Style {style_name} should work"
            
            # Close result to release any file handles
            result.close()


# Test: Data flow
class TestDataFlow:
    """Test data flow through the system"""
    
    def test_text_flow_from_input_to_overlay(self, tmp_path):
        """TC123: Test text flows correctly from input to overlay"""
        import text_overlay
        
        test_text = "Hello Integration Test!"
        
        # Create image
        img = Image.new('RGB', (400, 600), color=(128, 128, 128))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        output_path = tmp_path / "output.jpg"
        
        # Add text
        result = text_overlay.add_text_to_image(
            str(input_path),
            test_text,
            output_path=str(output_path)
        )
        
        # Verify result
        assert output_path.exists(), "Output should be created"
        assert result.size == (400, 600), "Dimensions should be preserved"
    
    def test_style_selection_flow(self, tmp_path):
        """TC124: Test style selection and application flow"""
        import photo_styles
        from config import PHOTO_STYLES
        
        # Create test image
        img = Image.new('RGB', (100, 100), color=(255, 0, 0))  # Red
        input_path = tmp_path / "red.jpg"
        img.save(input_path)
        
        # Test each style
        for style_key in PHOTO_STYLES.keys():
            result = photo_styles.apply_style(str(input_path), style_key)
            
            # All should return valid images
            assert result is not None, f"Style {style_key} should return image"
            assert result.mode == 'RGB', f"Style {style_key} should return RGB"


# Test: Error scenarios
class TestErrorScenarios:
    """Test error handling across components"""
    
    def test_missing_photo_file_graceful_failure(self):
        """TC125: Verify graceful handling of missing photo file"""
        import photo_styles
        
        with pytest.raises(Exception):
            photo_styles.apply_style('/nonexistent/photo.jpg', 'bw')
    
    def test_missing_audio_file_graceful_failure(self):
        """TC126: Verify graceful handling of missing audio file"""
        import video_generator
        
        result = video_generator.generate_video(
            '/nonexistent/photo.jpg',
            '/nonexistent/audio.wav',
            '/nonexistent/output.mp4'
        )
        
        assert result is False, "Should return False for missing files"
    
    def test_invalid_style_graceful_handling(self, tmp_path):
        """TC127: Verify graceful handling of invalid style"""
        import photo_styles
        
        img = Image.new('RGB', (100, 100))
        input_path = tmp_path / "input.jpg"
        img.save(input_path)
        
        # Invalid style should default to original
        result = photo_styles.apply_style(str(input_path), 'invalid_style')
        assert result is not None, "Invalid style should not crash"


# Test: Performance and limits
class TestPerformanceAndLimits:
    """Test performance and system limits"""
    
    def test_large_number_of_users(self):
        """TC128: Verify system handles many concurrent users"""
        import states
        
        user_ids = list(range(700000, 700100))  # 100 users
        
        try:
            # Create data for many users
            for uid in user_ids:
                data = states.get_user_data(uid)
                data['text'] = f'Text for user {uid}'
            
            # Verify all exist
            for uid in user_ids:
                assert states.get_user_data(uid)['text'] == f'Text for user {uid}'
        finally:
            # Cleanup
            for uid in user_ids:
                if uid in states.user_data:
                    del states.user_data[uid]
    
    def test_state_memory_cleanup(self):
        """TC129: Verify state memory is properly cleaned"""
        import states
        
        test_user_id = 700200
        
        try:
            # Create user data
            data = states.get_user_data(test_user_id)
            data['text'] = 'Test text'
            data['photo_path'] = '/fake/path.jpg'
            
            # Get initial user count
            initial_count = len(states.user_data)
            
            # Reset user
            states.reset_user_data(test_user_id)
            
            # User data should be reset but entry may still exist
            data = states.get_user_data(test_user_id)
            assert data['text'] is None, "Text should be None after reset"
            assert data['state'] == states.STATE_START, "State should be START after reset"
        finally:
            if test_user_id in states.user_data:
                del states.user_data[test_user_id]


# Test: Cleanup integration
class TestCleanupIntegration:
    """Test cleanup integration"""
    
    def test_cleanup_removes_temp_files(self, tmp_path):
        """TC130: Verify cleanup removes temporary files"""
        import utils
        
        # Create old temp file
        old_file = tmp_path / "old_temp.jpg"
        old_file.write_text("content")
        
        import time
        old_time = time.time() - 1000
        os.utime(str(old_file), (old_time, old_time))
        
        original_temp = utils.TEMP_DIR
        original_interval = utils.CLEANUP_INTERVAL
        
        utils.TEMP_DIR = str(tmp_path)
        utils.CLEANUP_INTERVAL = 100
        
        try:
            utils.cleanup_old_files()
            assert not old_file.exists(), "Old temp file should be removed"
        finally:
            utils.TEMP_DIR = original_temp
            utils.CLEANUP_INTERVAL = original_interval


if __name__ == '__main__':
    pytest.main([__file__, '-v'])