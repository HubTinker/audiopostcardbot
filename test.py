"""
Quick test - just verify imports work
"""
import sys

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    
    try:
        from config import BOT_TOKEN, VIDEO_FORMATS, PHOTO_STYLES
        print("[OK] config.py")
    except Exception as e:
        print("[ERROR] config.py: %s" % e)
        return False
    
    try:
        from states import get_user_data, set_state, STATE_START
        print("[OK] states.py")
    except Exception as e:
        print("[ERROR] states.py: %s" % e)
        return False
    
    try:
        from photo_styles import apply_style
        print("[OK] photo_styles.py")
    except Exception as e:
        print("[ERROR] photo_styles.py: %s" % e)
        return False
    
    try:
        from text_overlay import add_text_to_image
        print("[OK] text_overlay.py")
    except Exception as e:
        print("[ERROR] text_overlay.py: %s" % e)
        return False
    
    try:
        from video_generator import generate_video
        print("[OK] video_generator.py")
    except Exception as e:
        print("[ERROR] video_generator.py: %s" % e)
        return False
    
    try:
        from utils import cleanup_old_files, format_duration
        print("[OK] utils.py")
    except Exception as e:
        print("[ERROR] utils.py: %s" % e)
        return False
    
    # Skip handlers test - requires BOT_TOKEN
    print("[SKIP] handlers.py (requires BOT_TOKEN)")
    
    print("\n[SUCCESS] All core modules loaded successfully!")
    print("\nTo run the bot:")
    print("1. Copy .env.example to .env")
    print("2. Add your BOT_TOKEN from @BotFather")
    print("3. Run: python main.py")
    
    return True

if __name__ == '__main__':
    success = test_imports()
    sys.exit(0 if success else 1)