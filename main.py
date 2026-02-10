import os
import sys

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import BOT_TOKEN, TEMP_DIR, OUTPUT_DIR
from utils import start_cleanup_scheduler

def main():
    """Main entry point"""
    print("Starting AudioPostcardBot...")
    
    # Check if BOT_TOKEN is set
    if not BOT_TOKEN or BOT_TOKEN == 'your_bot_token_here':
        print("\n[ERROR] BOT_TOKEN not configured!")
        print("\nPlease:")
        print("1. Copy .env.example to .env")
        print("2. Get your bot token from @BotFather in Telegram")
        print("3. Add it to .env file: BOT_TOKEN=your_token_here")
        print("\nThen run the bot again.")
        sys.exit(1)
    
    print(f"[OK] Temp directory: {TEMP_DIR}")
    print(f"[OK] Output directory: {OUTPUT_DIR}")
    
    # Create directories if they don't exist
    os.makedirs(TEMP_DIR, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # Import handlers only after token check
    try:
        from handlers import bot
    except Exception as e:
        print(f"[ERROR] Failed to load handlers: {e}")
        sys.exit(1)
    
    # Start cleanup scheduler
    start_cleanup_scheduler()
    print("[OK] Cleanup scheduler started")
    
    print("[OK] Bot is ready!")
    print("Press Ctrl+C to stop")
    
    try:
        # Start bot with infinity polling
        bot.infinity_polling(timeout=60, long_polling_timeout=30)
    except KeyboardInterrupt:
        print("\n[STOP] Bot stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"[ERROR] {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()