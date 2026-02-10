import os
from moviepy import ImageClip, AudioFileClip
from PIL import Image
import tempfile
import subprocess

def convert_ogg_to_wav(ogg_path):
    """Convert OGG to WAV using FFmpeg"""
    wav_path = ogg_path.replace('.ogg', '.wav')
    try:
        subprocess.run([
            'ffmpeg', '-y', '-i', ogg_path, '-ar', '44100', '-ac', '2', wav_path
        ], check=True, capture_output=True)
        return wav_path
    except Exception as e:
        print(f"Error converting OGG to WAV: {e}")
        return None

def generate_video(photo_path, voice_path, output_path, video_format='stories', text=None, text_position='center'):
    """Generate MP4 video from photo and voice"""
    
    temp_wav_path = None
    temp_img_path = None
    
    try:
        # Convert OGG to WAV if needed
        if voice_path.endswith('.ogg'):
            print(f"Converting OGG to WAV: {voice_path}")
            temp_wav_path = convert_ogg_to_wav(voice_path)
            if temp_wav_path and os.path.exists(temp_wav_path):
                audio_path = temp_wav_path
            else:
                audio_path = voice_path
        else:
            audio_path = voice_path
        
        # Get audio duration
        print(f"Loading audio: {audio_path}")
        audio = AudioFileClip(audio_path)
        duration = audio.duration
        print(f"Audio duration: {duration} seconds")
        
        # Load image
        print(f"Loading image: {photo_path}")
        img = Image.open(photo_path)
        
        # Get target dimensions
        from config import VIDEO_FORMATS
        target_width, target_height = VIDEO_FORMATS.get(video_format, VIDEO_FORMATS['stories'])
        
        # Resize image to fit target format (cover mode - crop if needed)
        img_width, img_height = img.size
        img_ratio = img_width / img_height
        target_ratio = target_width / target_height
        
        if img_ratio > target_ratio:
            # Image is wider, crop width
            new_width = int(img_height * target_ratio)
            left = (img_width - new_width) // 2
            img = img.crop((left, 0, left + new_width, img_height))
        else:
            # Image is taller, crop height
            new_height = int(img_width / target_ratio)
            top = (img_height - new_height) // 2
            img = img.crop((0, top, img_width, top + new_height))
        
        # Resize to target
        img = img.resize((target_width, target_height), Image.Resampling.LANCZOS)
        
        # Save temporary image
        temp_img_path = tempfile.mktemp(suffix='.png', dir='temp')
        img.save(temp_img_path)
        
        # Create video clip
        print(f"Creating video clip...")
        video = ImageClip(temp_img_path, duration=duration)
        video = video.with_audio(audio)
        
        # Write video file
        print(f"Rendering video to: {output_path}")
        video.write_videofile(
            output_path,
            fps=24,
            codec='libx264',
            audio_codec='aac',
            bitrate='3000k',  # Reduced for smaller file size
            audio_bitrate='128k',
            threads=4,
            logger=None,
            preset='fast'  # Faster encoding
        )
        
        print(f"Video generated successfully!")
        
        # Cleanup
        video.close()
        audio.close()
        
        if temp_img_path and os.path.exists(temp_img_path):
            os.remove(temp_img_path)
        if temp_wav_path and os.path.exists(temp_wav_path):
            os.remove(temp_wav_path)
        
        return True
        
    except Exception as e:
        print(f"Error generating video: {e}")
        import traceback
        traceback.print_exc()
        
        # Cleanup on error
        if temp_img_path and os.path.exists(temp_img_path):
            try:
                os.remove(temp_img_path)
            except:
                pass
        if temp_wav_path and os.path.exists(temp_wav_path):
            try:
                os.remove(temp_wav_path)
            except:
                pass
        
        return False