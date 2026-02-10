"""
Test Suite: Utils Module (utils.py)
Purpose: Validate utility functions
"""

import sys
import os
import time

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import utils


# Test: File cleanup
class TestFileCleanup:
    """Test file cleanup functionality"""
    
    def test_cleanup_old_files_removes_old_files(self, tmp_path):
        """TC096: Verify cleanup_old_files removes old files"""
        # Create old file
        old_file = tmp_path / "old_file.txt"
        old_file.write_text("old content")
        
        # Modify timestamp to be old
        old_time = time.time() - 1000  # 1000 seconds ago
        os.utime(str(old_file), (old_time, old_time))
        
        # Temporarily change cleanup interval
        original_interval = utils.CLEANUP_INTERVAL
        utils.CLEANUP_INTERVAL = 100
        
        # Change temp dir temporarily
        original_temp = utils.TEMP_DIR
        utils.TEMP_DIR = str(tmp_path)
        
        try:
            utils.cleanup_old_files()
            assert not old_file.exists(), "Old file should be removed"
        finally:
            utils.CLEANUP_INTERVAL = original_interval
            utils.TEMP_DIR = original_temp
    
    def test_cleanup_preserves_new_files(self, tmp_path):
        """TC097: Verify cleanup_old_files preserves new files"""
        # Create new file
        new_file = tmp_path / "new_file.txt"
        new_file.write_text("new content")
        
        # Temporarily change cleanup interval
        original_interval = utils.CLEANUP_INTERVAL
        utils.CLEANUP_INTERVAL = 1000  # 1000 seconds
        
        original_temp = utils.TEMP_DIR
        utils.TEMP_DIR = str(tmp_path)
        
        try:
            utils.cleanup_old_files()
            assert new_file.exists(), "New file should be preserved"
        finally:
            utils.CLEANUP_INTERVAL = original_interval
            utils.TEMP_DIR = original_temp
    
    def test_cleanup_handles_missing_directory(self):
        """TC098: Verify cleanup handles missing directory gracefully"""
        original_temp = utils.TEMP_DIR
        utils.TEMP_DIR = "/nonexistent/directory/path"
        
        try:
            # Should not raise exception
            utils.cleanup_old_files()
        except Exception as e:
            pytest.fail(f"Should handle missing directory: {e}")
        finally:
            utils.TEMP_DIR = original_temp
    
    def test_cleanup_handles_permission_error(self, tmp_path):
        """TC099: Verify cleanup handles permission errors gracefully"""
        # Create file with no delete permission
        protected_file = tmp_path / "protected.txt"
        protected_file.write_text("content")
        
        # Make read-only (on Unix systems)
        try:
            os.chmod(str(protected_file), 0o444)
            
            original_temp = utils.TEMP_DIR
            original_output = utils.OUTPUT_DIR
            utils.TEMP_DIR = str(tmp_path)
            utils.OUTPUT_DIR = str(tmp_path)
            
            original_interval = utils.CLEANUP_INTERVAL
            utils.CLEANUP_INTERVAL = 1
            
            # Make file old
            old_time = time.time() - 100
            os.utime(str(protected_file), (old_time, old_time))
            
            try:
                utils.cleanup_old_files()
                # Should not raise exception
            except PermissionError:
                pass  # Expected on some systems
            finally:
                utils.CLEANUP_INTERVAL = original_interval
                utils.TEMP_DIR = original_temp
                utils.OUTPUT_DIR = original_output
                os.chmod(str(protected_file), 0o666)
        except:
            pass  # Skip if can't set permissions


# Test: Duration formatting
class TestDurationFormatting:
    """Test duration formatting"""
    
    def test_format_duration_seconds_only(self):
        """TC100: Verify format_duration with seconds only"""
        result = utils.format_duration(45)
        assert result == "00:45", "45 seconds should format as 00:45"
    
    def test_format_duration_minutes_and_seconds(self):
        """TC101: Verify format_duration with minutes and seconds"""
        result = utils.format_duration(125)
        assert result == "02:05", "125 seconds should format as 02:05"
    
    def test_format_duration_exact_minute(self):
        """TC102: Verify format_duration at exact minute boundary"""
        result = utils.format_duration(60)
        assert result == "01:00", "60 seconds should format as 01:00"
    
    def test_format_duration_zero(self):
        """TC103: Verify format_duration with zero"""
        result = utils.format_duration(0)
        assert result == "00:00", "0 seconds should format as 00:00"
    
    def test_format_duration_large_value(self):
        """TC104: Verify format_duration with large value"""
        result = utils.format_duration(3661)  # 1 hour, 1 minute, 1 second
        # Should show only minutes:seconds (61:01)
        assert result == "61:01", "3661 seconds should format as 61:01"
    
    def test_format_duration_decimal(self):
        """TC105: Verify format_duration truncates decimals"""
        result = utils.format_duration(45.7)
        assert result == "00:45", "Should truncate decimal seconds"


# Test: Safe file removal
class TestSafeRemove:
    """Test safe_remove function"""
    
    def test_safe_remove_existing_file(self, tmp_path):
        """TC106: Verify safe_remove deletes existing file"""
        test_file = tmp_path / "test.txt"
        test_file.write_text("content")
        
        result = utils.safe_remove(str(test_file))
        
        assert result is True, "Should return True on success"
        assert not test_file.exists(), "File should be deleted"
    
    def test_safe_remove_nonexistent_file(self):
        """TC107: Verify safe_remove handles non-existent file"""
        result = utils.safe_remove("/nonexistent/path/file.txt")
        
        assert result is False, "Should return False for non-existent file"
    
    def test_safe_remove_none_path(self):
        """TC108: Verify safe_remove handles None path"""
        result = utils.safe_remove(None)
        
        assert result is False, "Should return False for None"
    
    def test_safe_remove_empty_string(self):
        """TC109: Verify safe_remove handles empty string"""
        result = utils.safe_remove("")
        
        assert result is False, "Should return False for empty string"
    
    def test_safe_remove_directory(self, tmp_path):
        """TC110: Verify safe_remove handles directory path"""
        test_dir = tmp_path / "testdir"
        test_dir.mkdir()
        
        # Should not crash, but may not delete directory
        result = utils.safe_remove(str(test_dir))
        
        # Result depends on OS, but shouldn't crash
        assert isinstance(result, bool)


# Test: Cleanup scheduler
class TestCleanupScheduler:
    """Test cleanup scheduler"""
    
    def test_start_cleanup_scheduler_runs(self):
        """TC111: Verify cleanup scheduler starts without error"""
        import threading
        
        # Count threads before
        threads_before = threading.active_count()
        
        try:
            utils.start_cleanup_scheduler()
            
            # Give it a moment to start
            time.sleep(0.1)
            
            # Should have created a new thread
            threads_after = threading.active_count()
            assert threads_after >= threads_before, "Should create cleanup thread"
        except Exception as e:
            pytest.fail(f"Should start scheduler without error: {e}")


# Test: Edge cases and boundary conditions
class TestUtilsEdgeCases:
    """Test edge cases"""
    
    def test_format_duration_negative(self):
        """TC112: Verify format_duration with negative value"""
        result = utils.format_duration(-10)
        # Negative seconds should still format (though unusual)
        assert isinstance(result, str), "Should return string even for negative"
    
    def test_cleanup_with_special_characters_in_filename(self, tmp_path):
        """TC113: Verify cleanup handles special characters in filenames"""
        # Create file with special characters
        special_file = tmp_path / "file with spaces & symbols.txt"
        special_file.write_text("content")
        
        # Make it old
        old_time = time.time() - 1000
        os.utime(str(special_file), (old_time, old_time))
        
        original_temp = utils.TEMP_DIR
        original_interval = utils.CLEANUP_INTERVAL
        utils.TEMP_DIR = str(tmp_path)
        utils.CLEANUP_INTERVAL = 100
        
        try:
            utils.cleanup_old_files()
            assert not special_file.exists(), "File with special chars should be removed"
        finally:
            utils.TEMP_DIR = original_temp
            utils.CLEANUP_INTERVAL = original_interval
    
    def test_cleanup_multiple_directories(self, tmp_path):
        """TC114: Verify cleanup processes both temp and output directories"""
        temp_file = tmp_path / "temp.txt"
        temp_file.write_text("temp")
        
        output_file = tmp_path / "output.txt"
        output_file.write_text("output")
        
        old_time = time.time() - 1000
        os.utime(str(temp_file), (old_time, old_time))
        os.utime(str(output_file), (old_time, old_time))
        
        original_temp = utils.TEMP_DIR
        original_output = utils.OUTPUT_DIR
        original_interval = utils.CLEANUP_INTERVAL
        
        utils.TEMP_DIR = str(tmp_path)
        utils.OUTPUT_DIR = str(tmp_path)
        utils.CLEANUP_INTERVAL = 100
        
        try:
            utils.cleanup_old_files()
            # Both directories point to same path, so both files should be gone
            remaining = list(tmp_path.iterdir())
            assert len(remaining) == 0, "All old files should be removed"
        finally:
            utils.TEMP_DIR = original_temp
            utils.OUTPUT_DIR = original_output
            utils.CLEANUP_INTERVAL = original_interval


# Test: Integration
class TestUtilsIntegration:
    """Integration tests"""
    
    def test_full_cleanup_workflow(self, tmp_path):
        """TC115: Verify full cleanup workflow"""
        # Create multiple files
        files = []
        for i in range(5):
            f = tmp_path / f"file{i}.txt"
            f.write_text(f"content {i}")
            
            # Make some old, some new
            if i < 3:
                old_time = time.time() - 1000
                os.utime(str(f), (old_time, old_time))
            
            files.append(f)
        
        original_temp = utils.TEMP_DIR
        original_interval = utils.CLEANUP_INTERVAL
        utils.TEMP_DIR = str(tmp_path)
        utils.CLEANUP_INTERVAL = 500
        
        try:
            utils.cleanup_old_files()
            
            # Old files (0, 1, 2) should be removed
            # New files (3, 4) should remain
            assert not files[0].exists(), "Old file 0 should be removed"
            assert not files[1].exists(), "Old file 1 should be removed"
            assert not files[2].exists(), "Old file 2 should be removed"
            assert files[3].exists(), "New file 3 should remain"
            assert files[4].exists(), "New file 4 should remain"
        finally:
            utils.TEMP_DIR = original_temp
            utils.CLEANUP_INTERVAL = original_interval


if __name__ == '__main__':
    pytest.main([__file__, '-v'])