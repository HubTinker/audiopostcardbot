import os
import telebot
from telebot import types
from config import BOT_TOKEN, PHOTO_STYLES, VIDEO_FORMATS, TEXT_POSITIONS, MAX_PHOTO_SIZE, MAX_VOICE_DURATION
from states import (
    get_user_data, reset_user_data, set_state, get_state,
    STATE_START, STATE_TEXT, STATE_PHOTO, STATE_STYLE_SELECT, 
    STATE_VOICE, STATE_TEXT_POSITION, STATE_FORMAT_SELECT, STATE_GENERATING
)
from photo_styles import apply_style
from text_overlay import add_text_to_image
from video_generator import generate_video
from utils import safe_remove
import tempfile

# Initialize bot with support for large files
bot = telebot.TeleBot(BOT_TOKEN, parse_mode=None)

# Configure bot for large file uploads
telebot.apihelper.READ_TIMEOUT = 300  # 5 minutes
telebot.apihelper.CONNECT_TIMEOUT = 60  # 1 minute

# ==================== KEYBOARDS ====================

def get_style_keyboard():
    """Create style selection keyboard"""
    keyboard = types.InlineKeyboardMarkup(row_width=2)
    buttons = [
        types.InlineKeyboardButton(name, callback_data=f"style:{key}")
        for key, name in PHOTO_STYLES.items()
    ]
    keyboard.add(*buttons)
    return keyboard

def get_position_keyboard():
    """Create text position keyboard"""
    keyboard = types.InlineKeyboardMarkup(row_width=2)
    buttons = [
        types.InlineKeyboardButton(name, callback_data=f"position:{key}")
        for key, name in TEXT_POSITIONS.items()
    ]
    keyboard.add(*buttons)
    return keyboard

def get_format_keyboard():
    """Create video format keyboard"""
    keyboard = types.InlineKeyboardMarkup(row_width=1)
    buttons = [
        types.InlineKeyboardButton(f"📱 Stories (9:16)", callback_data="format:stories"),
        types.InlineKeyboardButton(f"⬜ Square (1:1)", callback_data="format:square"),
        types.InlineKeyboardButton(f"🖥️ Landscape (16:9)", callback_data="format:landscape")
    ]
    keyboard.add(*buttons)
    return keyboard

def get_restart_keyboard():
    """Create restart keyboard"""
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=1)
    keyboard.add(types.KeyboardButton("🔄 Создать новую открытку"))
    return keyboard

def remove_keyboard():
    """Remove reply keyboard"""
    return types.ReplyKeyboardRemove()

# ==================== COMMAND HANDLERS ====================

@bot.message_handler(commands=['start'])
def handle_start(message):
    """Handle /start command"""
    user_id = message.from_user.id
    reset_user_data(user_id)
    set_state(user_id, STATE_TEXT)
    
    welcome_text = """
👋 Привет! Я создам для тебя аудио-открытку!

📋 Что мне нужно:
1️⃣ Текст для открытки
2️⃣ Фото (будет фоном)
3️⃣ Голосовое сообщение (будет звуком)

🎨 Я добавлю текст на фото, применю стиль и создам видео с твоим голосом.

✏️ Отправь текст для открытки:
    """
    
    bot.send_message(
        message.chat.id, 
        welcome_text,
        reply_markup=remove_keyboard()
    )

@bot.message_handler(commands=['cancel'])
def handle_cancel(message):
    """Handle /cancel command"""
    user_id = message.from_user.id
    reset_user_data(user_id)
    
    bot.send_message(
        message.chat.id,
        "❌ Создание открытки отменено. Отправь /start для начала.",
        reply_markup=remove_keyboard()
    )

@bot.message_handler(commands=['help'])
def handle_help(message):
    """Handle /help command"""
    help_text = """
📖 Как использовать бота:

1. Отправь /start для начала
2. Отправь текст для открытки
3. Отправь фото (можно сжатое)
4. Выбери стиль для фото
5. Выбери позицию текста
6. Отправь голосовое сообщение
7. Выбери формат видео
8. Получи готовую открытку!

⚙️ Дополнительные команды:
/cancel - Отменить создание
/help - Показать помощь

🎨 Доступные стили:
- Оригинал
- Черно-белый
- Сепия
- Винтаж
- Яркий

📱 Форматы видео:
- Stories (1080x1920)
- Square (1080x1080)
- Landscape (1920x1080)
    """
    bot.send_message(message.chat.id, help_text)

# ==================== MESSAGE HANDLERS ====================

@bot.message_handler(func=lambda message: get_state(message.from_user.id) == STATE_TEXT, content_types=['text'])
def handle_text_input(message):
    """Handle text input"""
    user_id = message.from_user.id
    text = message.text
    
    if len(text) > 200:
        bot.send_message(
            message.chat.id,
            "❌ Текст слишком длинный. Максимум 200 символов. Отправь короче:"
        )
        return
    
    data = get_user_data(user_id)
    data['text'] = text
    set_state(user_id, STATE_PHOTO)
    
    preview_text = f"✅ Текст сохранён:\n\n{text[:100]}{'...' if len(text) > 100 else ''}\n\n📸 Теперь отправь фото для фона:"
    bot.send_message(message.chat.id, preview_text)

@bot.message_handler(func=lambda message: get_state(message.from_user.id) == STATE_PHOTO, content_types=['photo'])
def handle_photo(message):
    """Handle photo input"""
    user_id = message.from_user.id
    
    # Get largest photo
    photo = message.photo[-1]
    file_size = photo.file_size
    
    if file_size > MAX_PHOTO_SIZE:
        bot.send_message(
            message.chat.id,
            f"❌ Фото слишком большое ({file_size // 1024 // 1024}MB). Максимум 10MB. Отправь другое фото:"
        )
        return
    
    # Download photo
    file_info = bot.get_file(photo.file_id)
    downloaded_file = bot.download_file(file_info.file_path)
    
    # Save to temp
    temp_path = tempfile.mktemp(suffix='.jpg', dir='temp')
    with open(temp_path, 'wb') as f:
        f.write(downloaded_file)
    
    data = get_user_data(user_id)
    data['photo_path'] = temp_path
    set_state(user_id, STATE_STYLE_SELECT)
    
    bot.send_message(
        message.chat.id,
        "✅ Фото получено!\n\n🎨 Выбери стиль для фото:",
        reply_markup=get_style_keyboard()
    )

@bot.message_handler(func=lambda message: get_state(message.from_user.id) == STATE_PHOTO, content_types=['document'])
def handle_photo_as_document(message):
    """Handle photo sent as document"""
    user_id = message.from_user.id
    
    if not message.document.mime_type.startswith('image/'):
        bot.send_message(message.chat.id, "❌ Это не изображение. Отправь фото:")
        return
    
    if message.document.file_size > MAX_PHOTO_SIZE:
        bot.send_message(
            message.chat.id,
            f"❌ Фото слишком большое. Максимум 10MB. Отправь другое фото:"
        )
        return
    
    # Download file
    file_info = bot.get_file(message.document.file_id)
    downloaded_file = bot.download_file(file_info.file_path)
    
    # Save to temp
    temp_path = tempfile.mktemp(suffix='.jpg', dir='temp')
    with open(temp_path, 'wb') as f:
        f.write(downloaded_file)
    
    data = get_user_data(user_id)
    data['photo_path'] = temp_path
    set_state(user_id, STATE_STYLE_SELECT)
    
    bot.send_message(
        message.chat.id,
        "✅ Фото получено!\n\n🎨 Выбери стиль для фото:",
        reply_markup=get_style_keyboard()
    )

@bot.message_handler(func=lambda message: get_state(message.from_user.id) == STATE_VOICE, content_types=['voice', 'audio'])
def handle_voice(message):
    """Handle voice message"""
    user_id = message.from_user.id
    
    # Check if voice or audio
    if message.voice:
        voice = message.voice
        duration = voice.duration
    elif message.audio:
        voice = message.audio
        duration = voice.duration
    else:
        bot.send_message(
            message.chat.id,
            "❌ Отправь голосовое сообщение или аудиофайл:"
        )
        return
    
    # Check duration
    if duration > MAX_VOICE_DURATION:
        bot.send_message(
            message.chat.id,
            f"❌ Голосовое слишком длинное ({duration} сек). Максимум {MAX_VOICE_DURATION} сек. Отправь короче:"
        )
        return
    
    # Get file info
    try:
        file_info = bot.get_file(voice.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
    except Exception as e:
        print(f"Error downloading voice: {e}")
        bot.send_message(
            message.chat.id,
            "❌ Ошибка при загрузке голосового. Попробуй ещё раз:"
        )
        return
    
    # Save to temp
    temp_path = tempfile.mktemp(suffix='.ogg', dir='temp')
    with open(temp_path, 'wb') as f:
        f.write(downloaded_file)
    
    data = get_user_data(user_id)
    data['voice_path'] = temp_path
    set_state(user_id, STATE_TEXT_POSITION)
    
    bot.send_message(
        message.chat.id,
        f"✅ Голосовое получено ({duration} сек)!\n\n📍 Выбери позицию текста:",
        reply_markup=get_position_keyboard()
    )

# ==================== CALLBACK HANDLERS ====================

@bot.callback_query_handler(func=lambda call: call.data.startswith('style:'))
def handle_style_callback(call):
    """Handle style selection"""
    user_id = call.from_user.id
    style = call.data.split(':')[1]
    
    data = get_user_data(user_id)
    data['style'] = style
    set_state(user_id, STATE_VOICE)
    
    bot.edit_message_text(
        f"✅ Стиль выбран: {PHOTO_STYLES[style]}\n\n🎤 Отправь голосовое сообщение (макс. {MAX_VOICE_DURATION} сек):",
        call.message.chat.id,
        call.message.message_id
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith('position:'))
def handle_position_callback(call):
    """Handle text position selection"""
    user_id = call.from_user.id
    position = call.data.split(':')[1]
    
    data = get_user_data(user_id)
    data['text_position'] = position
    set_state(user_id, STATE_FORMAT_SELECT)
    
    bot.edit_message_text(
        f"✅ Позиция текста: {TEXT_POSITIONS[position]}\n\n📱 Выбери формат видео:",
        call.message.chat.id,
        call.message.message_id,
        reply_markup=get_format_keyboard()
    )

@bot.callback_query_handler(func=lambda call: call.data.startswith('format:'))
def handle_format_callback(call):
    """Handle video format selection and generate video"""
    user_id = call.from_user.id
    video_format = call.data.split(':')[1]
    
    data = get_user_data(user_id)
    data['video_format'] = video_format
    set_state(user_id, STATE_GENERATING)
    
    bot.edit_message_text(
        "⏳ Генерирую видео... Это может занять несколько секунд.",
        call.message.chat.id,
        call.message.message_id
    )
    
    try:
        # Generate video
        output_path = tempfile.mktemp(suffix='.mp4', dir='output')
        
        # Step 1: Apply style to photo
        styled_photo_path = tempfile.mktemp(suffix='.png', dir='temp')
        from PIL import Image
        styled_img = apply_style(data['photo_path'], data['style'])
        styled_img.save(styled_photo_path)
        
        # Step 2: Crop and resize to video format FIRST (before adding text)
        from config import VIDEO_FORMATS
        target_width, target_height = VIDEO_FORMATS.get(data['video_format'], VIDEO_FORMATS['stories'])
        
        img = Image.open(styled_photo_path)
        img_width, img_height = img.size
        img_ratio = img_width / img_height
        target_ratio = target_width / target_height
        
        # Crop to match target aspect ratio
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
        
        # Resize to target dimensions
        img = img.resize((target_width, target_height), Image.Resampling.LANCZOS)
        
        # Save cropped image
        cropped_photo_path = tempfile.mktemp(suffix='.png', dir='temp')
        img.save(cropped_photo_path)
        
        # Step 3: Add text overlay (NOW on already cropped image)
        photo_with_text_path = tempfile.mktemp(suffix='.png', dir='temp')
        add_text_to_image(
            cropped_photo_path,
            data['text'],
            position=data['text_position'],
            output_path=photo_with_text_path
        )
        
        # Step 4: Generate video
        success = generate_video(
            photo_with_text_path,
            data['voice_path'],
            output_path,
            video_format=data['video_format'],
            text=data['text'],
            text_position=data['text_position']
        )
        
        if success:
            # Check file size (Telegram limit: 50MB for bots)
            file_size = os.path.getsize(output_path) / (1024 * 1024)  # MB
            print(f"Video size: {file_size:.1f} MB")
            
            if file_size > 45:
                bot.send_message(
                    call.message.chat.id,
                    "⚠️ Видео слишком большое для отправки. Попробуйте более короткое голосовое сообщение.",
                    reply_markup=get_restart_keyboard()
                )
                safe_remove(styled_photo_path)
                safe_remove(photo_with_text_path)
                safe_remove(output_path)
                set_state(user_id, STATE_START)
                return
            
            # Notify user about sending
            bot.send_message(
                call.message.chat.id,
                f"📤 Отправляю видео ({file_size:.1f} MB)..."
            )
            
            sent = False
            retry_count = 0
            max_retries = 2
            
            while not sent and retry_count < max_retries:
                try:
                    with open(output_path, 'rb') as video_file:
                        if file_size > 20:  # If video is large (>20MB), send as document
                            print(f"Large file ({file_size:.1f}MB), sending as document")
                            bot.send_document(
                                call.message.chat.id,
                                video_file,
                                caption="🎉 Ваша аудио-открытка готова! (отправлено как файл)",
                                reply_markup=get_restart_keyboard(),
                                timeout=300,
                                visible_file_name="audio_postcard.mp4"
                            )
                        else:
                            bot.send_video(
                                call.message.chat.id,
                                video_file,
                                caption="🎉 Ваша аудио-открытка готова!",
                                reply_markup=get_restart_keyboard(),
                                timeout=300
                            )
                    sent = True
                except Exception as send_error:
                    retry_count += 1
                    print(f"Send attempt {retry_count} failed: {send_error}")
                    if retry_count < max_retries:
                        print("Retrying...")
                        import time
                        time.sleep(3)
                    else:
                        # Final fallback: send as document
                        try:
                            print("Falling back to document send")
                            with open(output_path, 'rb') as video_file:
                                bot.send_document(
                                    call.message.chat.id,
                                    video_file,
                                    caption="🎉 Ваша аудио-открытка готова!",
                                    reply_markup=get_restart_keyboard(),
                                    timeout=300
                                )
                            sent = True
                        except Exception as doc_error:
                            print(f"Document send also failed: {doc_error}")
                            raise send_error
            
            data['output_path'] = output_path
            set_state(user_id, STATE_START)
        else:
            bot.send_message(
                call.message.chat.id,
                "❌ Ошибка при генерации видео. Попробуй снова /start"
            )
            reset_user_data(user_id)
        
        # Cleanup temp files
        safe_remove(styled_photo_path)
        safe_remove(cropped_photo_path)
        safe_remove(photo_with_text_path)
        
    except Exception as e:
        print(f"Error generating video: {e}")
        bot.send_message(
            call.message.chat.id,
            f"❌ Произошла ошибка: {str(e)}\nПопробуй снова /start"
        )
        reset_user_data(user_id)

# ==================== RESTART HANDLER ====================

@bot.message_handler(func=lambda message: message.text == "🔄 Создать новую открытку")
def handle_restart(message):
    """Handle restart button"""
    handle_start(message)

# ==================== ERROR HANDLERS ====================

@bot.message_handler(func=lambda message: get_state(message.from_user.id) == STATE_TEXT, content_types=['photo', 'voice', 'audio', 'document'])
def wrong_type_text_state(message):
    """Handle wrong content type in text state"""
    bot.send_message(
        message.chat.id,
        "❌ Сначала нужно отправить текст. Отправь текст для открытки:"
    )

@bot.message_handler(func=lambda message: get_state(message.from_user.id) == STATE_PHOTO, content_types=['text', 'voice', 'audio'])
def wrong_type_photo_state(message):
    """Handle wrong content type in photo state"""
    bot.send_message(
        message.chat.id,
        "❌ Сейчас нужно фото. Отправь изображение:"
    )

@bot.message_handler(func=lambda message: get_state(message.from_user.id) == STATE_VOICE, content_types=['text', 'photo'])
def wrong_type_voice_state(message):
    """Handle wrong content type in voice state"""
    bot.send_message(
        message.chat.id,
        f"❌ Сейчас нужно голосовое сообщение (макс. {MAX_VOICE_DURATION} сек):"
    )

@bot.message_handler(content_types=['text'])
def handle_other_text(message):
    """Handle other text messages"""
    bot.send_message(
        message.chat.id,
        "Отправь /start чтобы создать аудио-открытку"
    )