# FSM States
STATE_START = 'start'
STATE_TEXT = 'text'
STATE_PHOTO = 'photo'
STATE_STYLE_SELECT = 'style_select'
STATE_VOICE = 'voice'
STATE_TEXT_POSITION = 'text_position'
STATE_ANIMATION_SELECT = 'animation_select'
STATE_FORMAT_SELECT = 'format_select'
STATE_GENERATING = 'generating'

# User data storage (in-memory for MVP)
user_data = {}

def get_user_data(user_id):
    """Get or create user data"""
    if user_id not in user_data:
        user_data[user_id] = {
            'state': STATE_START,
            'text': None,
            'photo_path': None,
            'voice_path': None,
            'style': None,
            'text_position': None,
            'animation': 'static',  # Default: no animation
            'video_format': None,
            'output_path': None
        }
    return user_data[user_id]

def reset_user_data(user_id):
    """Reset user data to initial state"""
    # Cleanup files before reset
    data = user_data.get(user_id, {})
    
    for key in ['photo_path', 'voice_path', 'output_path']:
        if data.get(key) and os.path.exists(data[key]):
            try:
                os.remove(data[key])
            except:
                pass
    
    user_data[user_id] = {
        'state': STATE_START,
        'text': None,
        'photo_path': None,
        'voice_path': None,
        'style': None,
        'text_position': None,
        'animation': 'static',
        'video_format': None,
        'output_path': None
    }

def set_state(user_id, state):
    """Set user state"""
    data = get_user_data(user_id)
    data['state'] = state

def get_state(user_id):
    """Get user state"""
    return get_user_data(user_id).get('state', STATE_START)

import os