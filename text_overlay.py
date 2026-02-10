from PIL import Image, ImageDraw, ImageFont, ImageFilter
import textwrap

def add_text_to_image(image_path, text, position='center', output_path=None):
    """Add text overlay to image"""
    img = Image.open(image_path)
    draw = ImageDraw.Draw(img)
    width, height = img.size
    
    # Handle empty text
    if not text:
        if output_path:
            img.save(output_path)
        return img
    
    # Wrap text
    max_chars = min(30, len(text) // 2 + 10) if len(text) > 30 else max(len(text), 1)
    wrapped_text = textwrap.fill(text, width=max_chars)
    lines = wrapped_text.split('\n')
    
    # Calculate font size based on image size and text length
    base_font_size = min(width // 15, 80)
    if len(text) > 100:
        base_font_size = min(width // 20, 60)
    elif len(text) > 50:
        base_font_size = min(width // 18, 70)
    
    # Try to load system font, fallback to default
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", base_font_size)
    except:
        try:
            font = ImageFont.truetype("arial.ttf", base_font_size)
        except:
            font = ImageFont.load_default()
    
    # Calculate text dimensions
    line_heights = []
    max_line_width = 0
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        line_width = bbox[2] - bbox[0]
        line_height = bbox[3] - bbox[1]
        line_heights.append(line_height)
        max_line_width = max(max_line_width, line_width)
    
    total_height = sum(line_heights) + (len(lines) - 1) * (base_font_size // 4)
    
    # Calculate position
    if position == 'center':
        y_start = (height - total_height) // 2
    else:  # bottom
        y_start = height - total_height - (height // 10)
    
    # Draw text with shadow
    shadow_offset = max(2, base_font_size // 25)
    
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font)
        line_width = bbox[2] - bbox[0]
        x = (width - line_width) // 2
        y = y_start + sum(line_heights[:i]) + i * (base_font_size // 4)
        
        # Draw shadow
        draw.text((x + shadow_offset, y + shadow_offset), line, font=font, fill=(0, 0, 0, 180))
        # Draw text
        draw.text((x, y), line, font=font, fill=(255, 255, 255, 255))
    
    if output_path:
        img.save(output_path)
    
    return img