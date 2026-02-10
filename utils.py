import os
import time
import threading
from config import TEMP_DIR, OUTPUT_DIR, CLEANUP_INTERVAL

def cleanup_old_files():
    """Remove old temporary files"""
    current_time = time.time()
    
    for directory in [TEMP_DIR, OUTPUT_DIR]:
        if not os.path.exists(directory):
            continue
            
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            try:
                # Check if file is older than cleanup interval
                file_age = current_time - os.path.getmtime(file_path)
                if file_age > CLEANUP_INTERVAL:
                    os.remove(file_path)
                    print(f"Cleaned up: {file_path}")
            except Exception as e:
                print(f"Error cleaning up {file_path}: {e}")

def start_cleanup_scheduler():
    """Start background thread for periodic cleanup"""
    def cleanup_loop():
        while True:
            cleanup_old_files()
            time.sleep(CLEANUP_INTERVAL)
    
    thread = threading.Thread(target=cleanup_loop, daemon=True)
    thread.start()

def format_duration(seconds):
    """Format seconds to mm:ss"""
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes:02d}:{secs:02d}"

def safe_remove(file_path):
    """Safely remove a file"""
    try:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
            return True
    except Exception as e:
        print(f"Error removing file {file_path}: {e}")
    return False