import os
from dotenv import load_dotenv

load_dotenv()

# Bot Configuration
BOT_TOKEN = os.getenv('BOT_TOKEN')
ADMIN_ID = os.getenv('ADMIN_ID')

# Paths
TEMP_DIR = 'temp'
OUTPUT_DIR = 'output'

# Video Formats
VIDEO_FORMATS = {
    'stories': (1080, 1920),
    'square': (1080, 1080),
    'landscape': (1920, 1080)
}

# Photo Styles
PHOTO_STYLES = {
    'original': 'Оригинал',
    'bw': 'Черно-белый',
    'sepia': 'Сепия',
    'vintage': 'Винтаж',
    'bright': 'Яркий'
}

# Limits
MAX_PHOTO_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_VOICE_DURATION = 60  # seconds
MAX_TEXT_LENGTH = 200

# Text Positions
TEXT_POSITIONS = {
    'center': 'По центру',
    'bottom': 'Снизу'
}

# Cleanup settings
CLEANUP_INTERVAL = int(os.getenv('CLEANUP_INTERVAL', '300'))

# Ensure directories exist
os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)