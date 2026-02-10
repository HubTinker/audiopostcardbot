from PIL import Image, ImageEnhance, ImageFilter, ImageDraw
import numpy as np

def apply_style(image_path, style_name):
    """Apply selected style to image"""
    img = Image.open(image_path)
    
    if style_name == 'bw':
        return black_white(img)
    elif style_name == 'sepia':
        return sepia(img)
    elif style_name == 'vintage':
        return vintage(img)
    elif style_name == 'bright':
        return bright(img)
    else:  # original
        return img

def black_white(img):
    """Convert to black and white"""
    return img.convert('L').convert('RGB')

def sepia(img):
    """Apply sepia tone"""
    img = img.convert('RGB')
    width, height = img.size
    pixels = img.load()
    
    for py in range(height):
        for px in range(width):
            r, g, b = img.getpixel((px, py))
            
            tr = int(0.393 * r + 0.769 * g + 0.189 * b)
            tg = int(0.349 * r + 0.686 * g + 0.168 * b)
            tb = int(0.272 * r + 0.534 * g + 0.131 * b)
            
            if tr > 255:
                tr = 255
            if tg > 255:
                tg = 255
            if tb > 255:
                tb = 255
                
            pixels[px, py] = (tr, tg, tb)
    
    return img

def vintage(img):
    """Apply vintage effect with vignette"""
    # First apply sepia
    img = sepia(img)
    
    # Add vignette effect
    width, height = img.size
    
    # Create vignette mask
    x = np.linspace(-1, 1, width)
    y = np.linspace(-1, 1, height)
    X, Y = np.meshgrid(x, y)
    R = np.sqrt(X**2 + Y**2)
    
    # Vignette intensity
    vignette = 1 - R * 0.4
    vignette = np.clip(vignette, 0.3, 1.0)
    
    # Apply vignette
    img_array = np.array(img).astype(float)
    for i in range(3):
        img_array[:, :, i] *= vignette
    
    return Image.fromarray(img_array.astype(np.uint8))

def bright(img):
    """Increase brightness and contrast"""
    # Convert to RGB if needed
    img = img.convert('RGB')
    
    # Increase brightness significantly for dark images
    arr = np.array(img).astype(float)
    
    # Apply brightness boost - add base value then multiply
    # This ensures even pure black becomes brighter
    arr = arr * 1.3 + 20
    arr = np.clip(arr, 0, 255)
    
    img = Image.fromarray(arr.astype(np.uint8))
    
    # Increase contrast
    enhancer = ImageEnhance.Contrast(img)
    img = enhancer.enhance(1.2)
    
    # Increase saturation
    enhancer = ImageEnhance.Color(img)
    img = enhancer.enhance(1.3)
    
    return img