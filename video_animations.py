"""
Video Animations Module
Provides simple preset animations for video backgrounds
"""

from moviepy import ImageClip, CompositeVideoClip, TextClip
from moviepy.video.fx.all import resize
import numpy as np


def apply_animation(image_path, duration, video_format='stories', animation_type='static'):
    """
    Apply animation to static image
    
    Args:
        image_path: Path to image
        duration: Video duration in seconds
        video_format: 'stories', 'square', or 'landscape'
        animation_type: 'static', 'pulse', 'pan_horizontal', 'pan_vertical'
    
    Returns:
        ImageClip with animation applied
    """
    if animation_type == 'pulse':
        return create_pulse_animation(image_path, duration)
    elif animation_type == 'pan_horizontal':
        return create_pan_animation(image_path, duration, direction='horizontal')
    elif animation_type == 'pan_vertical':
        return create_pan_animation(image_path, duration, direction='vertical')
    else:  # static
        return ImageClip(image_path, duration=duration)


def create_pulse_animation(image_path, duration, min_scale=1.0, max_scale=1.1):
    """
    Create slow pulse/zoom animation
    Zooms in and out smoothly over the duration
    """
    # Load image at larger size to allow zooming
    base_clip = ImageClip(image_path)
    
    def scale_func(t):
        """Calculate scale for time t"""
        # One complete pulse cycle over the duration
        progress = t / duration
        # Sine wave between min_scale and max_scale
        import math
        scale = min_scale + (max_scale - min_scale) * (0.5 + 0.5 * math.sin(progress * 2 * math.pi))
        return scale
    
    # Create clip with scaling
    def make_frame(t):
        scale = scale_func(t)
        frame = base_clip.get_frame(t)
        from scipy.ndimage import zoom
        # Calculate zoom factors
        zoom_factor = scale
        zoomed = zoom(frame, (zoom_factor, zoom_factor, 1), order=1)
        # Crop center to original size
        h, w = frame.shape[:2]
        zh, zw = zoomed.shape[:2]
        start_h = (zh - h) // 2
        start_w = (zw - w) // 2
        return zoomed[start_h:start_h+h, start_w:start_w+w]
    
    return base_clip.with_duration(duration).with_make_frame(make_frame)


def create_pan_animation(image_path, duration, direction='horizontal', pan_percent=0.1):
    """
    Create panning animation
    Slowly moves the image left-right or up-down
    """
    from PIL import Image
    
    # Load image
    img = Image.open(image_path)
    base_width, base_height = img.size
    
    # Create a larger canvas for panning
    if direction == 'horizontal':
        # Make wider for horizontal pan
        new_width = int(base_width * (1 + pan_percent * 2))
        new_height = base_height
        # Paste image in center
        canvas = Image.new('RGB', (new_width, new_height), color=(128, 128, 128))
        paste_x = (new_width - base_width) // 2
        canvas.paste(img, (paste_x, 0))
    else:  # vertical
        # Make taller for vertical pan
        new_width = base_width
        new_height = int(base_height * (1 + pan_percent * 2))
        canvas = Image.new('RGB', (new_width, new_height), color=(128, 128, 128))
        paste_y = (new_height - base_height) // 2
        canvas.paste(img, (0, paste_y))
    
    # Save temp canvas
    import tempfile
    import os
    temp_path = tempfile.mktemp(suffix='.png')
    canvas.save(temp_path)
    
    # Create clip
    base_clip = ImageClip(temp_path)
    
    def make_frame(t):
        """Calculate crop position for time t"""
        progress = t / duration
        
        if direction == 'horizontal':
            # Pan from left to right and back
            import math
            offset = int((new_width - base_width) * 0.5 * (1 + math.sin(progress * 2 * math.pi)))
            frame = base_clip.get_frame(t)
            return frame[:, offset:offset+base_width]
        else:
            # Pan from top to bottom and back
            import math
            offset = int((new_height - base_height) * 0.5 * (1 + math.sin(progress * 2 * math.pi)))
            frame = base_clip.get_frame(t)
            return frame[offset:offset+base_height, :]
    
    # Clean up temp file after creating clip
    clip = base_clip.with_duration(duration).with_make_frame(make_frame)
    
    # Note: temp_path will be cleaned up by utils.cleanup_old_files
    return clip


# Animation presets for user selection
ANIMATION_PRESETS = {
    'static': 'Статичное фото',
    'pulse': 'Пульсация (медленное увеличение)',
    'pan_horizontal': 'Панорама (движение влево-вправо)',
    'pan_vertical': 'Панорама (движение вверх-вниз)'
}