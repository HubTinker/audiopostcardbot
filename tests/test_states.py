"""
Test Suite: State Management Module (states.py)
Purpose: Validate FSM (Finite State Machine) user data management
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import states


# Test: User data initialization
class TestUserDataInitialization:
    """Test user data initialization and retrieval"""
    
    def test_get_user_data_creates_new_entry(self):
        """TC018: Verify get_user_data creates entry for new user"""
        test_user_id = 999999  # Non-existent user
        data = states.get_user_data(test_user_id)
        
        assert data is not None, "get_user_data should return data dict"
        assert 'state' in data, "Data should include 'state' field"
        assert data['state'] == states.STATE_START, "New user should start in STATE_START"
        
        # Cleanup
        if test_user_id in states.user_data:
            del states.user_data[test_user_id]
    
    def test_get_user_data_returns_existing(self):
        """TC019: Verify get_user_data returns existing data for known user"""
        test_user_id = 999998
        
        # First call creates entry
        data1 = states.get_user_data(test_user_id)
        data1['custom_field'] = 'test_value'
        
        # Second call should return same data
        data2 = states.get_user_data(test_user_id)
        assert data2['custom_field'] == 'test_value', "Should return same data object"
        
        # Cleanup
        if test_user_id in states.user_data:
            del states.user_data[test_user_id]
    
    def test_user_data_has_all_required_fields(self):
        """TC020: Verify user data structure has all required fields"""
        test_user_id = 999997
        data = states.get_user_data(test_user_id)
        
        required_fields = [
            'state', 'text', 'photo_path', 'voice_path', 
            'style', 'text_position', 'video_format', 'output_path'
        ]
        
        for field in required_fields:
            assert field in data, f"User data should include '{field}' field"
        
        # Cleanup
        if test_user_id in states.user_data:
            del states.user_data[test_user_id]


# Test: State management
class TestStateManagement:
    """Test state transitions"""
    
    def test_set_state_updates_state(self):
        """TC021: Verify set_state updates user state"""
        test_user_id = 999996
        
        states.set_state(test_user_id, states.STATE_TEXT)
        assert states.get_state(test_user_id) == states.STATE_TEXT
        
        states.set_state(test_user_id, states.STATE_PHOTO)
        assert states.get_state(test_user_id) == states.STATE_PHOTO
        
        # Cleanup
        if test_user_id in states.user_data:
            del states.user_data[test_user_id]
    
    def test_get_state_returns_start_for_unknown_user(self):
        """TC022: Verify get_state returns STATE_START for unknown user"""
        test_user_id = 999995
        
        # Ensure user doesn't exist
        if test_user_id in states.user_data:
            del states.user_data[test_user_id]
        
        state = states.get_state(test_user_id)
        assert state == states.STATE_START, "Unknown user should have STATE_START"
    
    def test_all_state_constants_defined(self):
        """TC023: Verify all state constants are defined"""
        required_states = [
            'STATE_START', 'STATE_TEXT', 'STATE_PHOTO', 
            'STATE_STYLE_SELECT', 'STATE_VOICE', 'STATE_TEXT_POSITION',
            'STATE_FORMAT_SELECT', 'STATE_GENERATING'
        ]
        
        for state_name in required_states:
            assert hasattr(states, state_name), f"State constant '{state_name}' should be defined"
            state_value = getattr(states, state_name)
            assert isinstance(state_value, str), f"State '{state_name}' should be a string"


# Test: Reset functionality
class TestResetFunctionality:
    """Test user data reset functionality"""
    
    def test_reset_user_data_clears_all_fields(self):
        """TC024: Verify reset_user_data clears all user data"""
        test_user_id = 999994
        
        # Set up some data
        data = states.get_user_data(test_user_id)
        data['text'] = 'Test text'
        data['style'] = 'vintage'
        data['state'] = states.STATE_GENERATING
        
        # Reset
        states.reset_user_data(test_user_id)
        
        # Verify cleared
        data = states.get_user_data(test_user_id)
        assert data['text'] is None, "text should be None after reset"
        assert data['style'] is None, "style should be None after reset"
        assert data['state'] == states.STATE_START, "state should be STATE_START after reset"
        
        # Cleanup
        if test_user_id in states.user_data:
            del states.user_data[test_user_id]
    
    def test_reset_cleans_up_files(self, tmp_path):
        """TC025: Verify reset_user_data cleans up temporary files"""
        test_user_id = 999993
        
        # Create temporary files
        photo_path = tmp_path / "test_photo.jpg"
        voice_path = tmp_path / "test_voice.ogg"
        output_path = tmp_path / "test_output.mp4"
        
        photo_path.write_text("fake photo")
        voice_path.write_text("fake voice")
        output_path.write_text("fake video")
        
        # Set up data with file paths
        data = states.get_user_data(test_user_id)
        data['photo_path'] = str(photo_path)
        data['voice_path'] = str(voice_path)
        data['output_path'] = str(output_path)
        
        # Reset
        states.reset_user_data(test_user_id)
        
        # Verify files are deleted
        assert not photo_path.exists(), "Photo file should be deleted"
        assert not voice_path.exists(), "Voice file should be deleted"
        assert not output_path.exists(), "Output file should be deleted"
        
        # Cleanup
        if test_user_id in states.user_data:
            del states.user_data[test_user_id]
    
    def test_reset_handles_missing_files_gracefully(self):
        """TC026: Verify reset_user_data handles missing files without error"""
        test_user_id = 999992
        
        # Set up data with non-existent file paths
        data = states.get_user_data(test_user_id)
        data['photo_path'] = '/nonexistent/path/photo.jpg'
        data['voice_path'] = '/nonexistent/path/voice.ogg'
        
        # Should not raise exception
        try:
            states.reset_user_data(test_user_id)
        except Exception as e:
            pytest.fail(f"reset_user_data should handle missing files gracefully: {e}")
        
        # Cleanup
        if test_user_id in states.user_data:
            del states.user_data[test_user_id]


# Test: Edge cases
class TestStateEdgeCases:
    """Test edge cases and boundary conditions"""
    
    def test_user_id_zero(self):
        """TC027: Verify system handles user_id = 0"""
        test_user_id = 0
        data = states.get_user_data(test_user_id)
        assert data is not None, "Should handle user_id = 0"
        
        # Cleanup
        if test_user_id in states.user_data:
            del states.user_data[test_user_id]
    
    def test_user_id_negative(self):
        """TC028: Verify system handles negative user_id"""
        test_user_id = -1
        data = states.get_user_data(test_user_id)
        assert data is not None, "Should handle negative user_id"
        
        # Cleanup
        if test_user_id in states.user_data:
            del states.user_data[test_user_id]
    
    def test_user_id_large_number(self):
        """TC029: Verify system handles very large user_id"""
        test_user_id = 999999999999999999
        data = states.get_user_data(test_user_id)
        assert data is not None, "Should handle large user_id"
        
        # Cleanup
        if test_user_id in states.user_data:
            del states.user_data[test_user_id]
    
    def test_multiple_users_isolated(self):
        """TC030: Verify multiple users have isolated data"""
        user1_id = 999991
        user2_id = 999990
        
        # Set different data for each user
        data1 = states.get_user_data(user1_id)
        data1['text'] = 'User 1 text'
        
        data2 = states.get_user_data(user2_id)
        data2['text'] = 'User 2 text'
        
        # Verify isolation
        assert states.get_user_data(user1_id)['text'] == 'User 1 text'
        assert states.get_user_data(user2_id)['text'] == 'User 2 text'
        
        # Cleanup
        for uid in [user1_id, user2_id]:
            if uid in states.user_data:
                del states.user_data[uid]
    
    def test_state_persistence_across_operations(self):
        """TC031: Verify state persists across multiple operations"""
        test_user_id = 999989
        
        # Perform multiple state changes
        states.set_state(test_user_id, states.STATE_TEXT)
        states.set_state(test_user_id, states.STATE_PHOTO)
        states.set_state(test_user_id, states.STATE_STYLE_SELECT)
        states.set_state(test_user_id, states.STATE_VOICE)
        
        # Verify final state
        assert states.get_state(test_user_id) == states.STATE_VOICE
        
        # Cleanup
        if test_user_id in states.user_data:
            del states.user_data[test_user_id]


# Test: Memory management
class TestMemoryManagement:
    """Test memory management and data cleanup"""
    
    def test_user_data_is_dict(self):
        """TC032: Verify user_data is a dictionary"""
        assert isinstance(states.user_data, dict), "user_data should be a dictionary"
    
    def test_multiple_resets_dont_fail(self):
        """TC033: Verify multiple resets don't cause errors"""
        test_user_id = 999988
        
        # Reset multiple times
        for _ in range(5):
            states.reset_user_data(test_user_id)
        
        # Should still work
        data = states.get_user_data(test_user_id)
        assert data['state'] == states.STATE_START
        
        # Cleanup
        if test_user_id in states.user_data:
            del states.user_data[test_user_id]


if __name__ == '__main__':
    pytest.main([__file__, '-v'])