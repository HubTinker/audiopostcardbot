# 🎬 AudioPostcardBot

> **Telegram-бот для создания аудио-открыток**  
> Превращайте текст, фото и голосовые сообщения в красивые MP4-видео!

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Telegram](https://img.shields.io/badge/Telegram-Bot-blue.svg)](https://telegram.org)

---

## 📖 Что делает этот бот?

AudioPostcardBot — это Telegram-бот, который позволяет создавать персонализированные видео-открытки:

📝 **Текст** → добавляется на фото с красивым оформлением  
📸 **Фото** → становится фоном открытки  
🎤 **Голосовое сообщение** → добавляется как аудиодорожка  
🎨 **Фильтры** → 5 стилей на выбор (B&W, сепия, винтаж и др.)  
📱 **Форматы** → Stories (9:16), Square (1:1), Landscape (16:9)

**Идеально для:**
- Поздравлений с днём рождения 🎂
- Романтических посланий 💌
- Благодарностей и признаний 💝
- Быстрых видео для Instagram/TikTok 📱

---

## 🚀 Быстрый старт

### 1. Клонируйте репозиторий

```bash
git clone <url-репозитория>
cd audiopostcardbot
```

### 2. Создайте бота в Telegram

1. Откройте [@BotFather](https://t.me/botfather) в Telegram
2. Отправьте команду `/newbot`
3. Придумайте имя и username для бота
4. **Скопируйте токен** (выглядит как `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 3. Настройте окружение

```bash
# Скопируйте шаблон конфигурации
cp .env.example .env

# Откройте .env в редакторе и добавьте токен
# Windows:
notepad .env

# Linux/Mac:
nano .env
```

**Содержимое .env:**
```env
BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
```

### 4. Установите зависимости

```bash
# Создайте виртуальное окружение (рекомендуется)
python -m venv venv

# Активируйте окружение
# Windows:
venv\Scripts\activate

# Linux/Mac:
source venv/bin/activate

# Установите зависимости
pip install -r requirements.txt
```

### 5. Установите FFmpeg

**MoviePy требует FFmpeg** для работы с видео:

**Windows:**
```powershell
# Через Chocolatey
choco install ffmpeg

# Или скачайте с https://ffmpeg.org/download.html
# Добавьте в PATH
```

**macOS:**
```bash
brew install ffmpeg
```

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**Проверка установки:**
```bash
ffmpeg -version
```

### 6. Запустите бота

```bash
python main.py
```

Вы увидите:
```
Starting AudioPostcardBot...
[OK] Temp directory: temp
[OK] Output directory: output
[OK] Cleanup scheduler started
[OK] Bot is ready!
Press Ctrl+C to stop
```

---

## 🎯 Как использовать бота

### Пошаговая инструкция для пользователей

**Шаг 1:** Отправьте `/start` боту

**Шаг 2:** Отправьте текст для открытки
- Максимум 200 символов
- Поддерживаются эмодзи ✨

**Шаг 3:** Отправьте фото
- Можно сжатое или оригинал
- Максимум 10 MB
- Поддерживаются JPG, PNG

**Шаг 4:** Выберите стиль фильтра
- 🎨 Оригинал
- ⚫ Черно-белый
- 🟤 Сепия
- 📷 Винтаж
- ✨ Яркий

**Шаг 5:** Выберите позицию текста
- 🎯 По центру
- ⬇️ Снизу

**Шаг 6:** Отправьте голосовое сообщение
- Максимум 60 секунд
- OGG или MP3

**Шаг 7:** Выберите формат видео
- 📱 Stories (1080×1920, 9:16)
- ⬜ Square (1080×1080, 1:1)
- 🖥️ Landscape (1920×1080, 16:9)

**Шаг 8:** Получите готовое видео! 🎉

---

## 🎮 Команды бота

| Команда | Описание |
|---------|----------|
| `/start` | 🚀 Начать создание новой открытки |
| `/cancel` | ❌ Отменить текущее создание |
| `/help` | ❓ Показать справку |

**Кнопки интерфейса:**
- 🔄 **Создать новую открытку** — начать сначала после получения видео

---

## 🏗️ Архитектура проекта

```
audiopostcardbot/
├── 📄 main.py                 # Точка входа, запуск бота
├── ⚙️  config.py              # Конфигурация и константы
├── 🎛️  handlers.py            # Обработчики сообщений Telegram
├── 📊 states.py               # FSM (Finite State Machine) состояния
├── 🎨 photo_styles.py         # Фильтры и стили для фото
├── ✏️  text_overlay.py        # Наложение текста на изображения
├── 🎬 video_generator.py      # Генерация MP4 с MoviePy
├── 🧹 utils.py                # Вспомогательные функции
├── 📝 requirements.txt        # Python-зависимости
├── 🔧 .env.example            # Шаблон конфигурации
├── 📖 README.md               # Этот файл
├── 📋 LICENSE                 # Лицензия MIT
├── 🧪 tests/                  # Тесты (186 тестов!)
├── 📁 temp/                   # Временные файлы
└── 📁 output/                 # Готовые видео
```

---

## 🛠️ Для разработчиков

### Структура FSM (Finite State Machine)

```
START → TEXT → PHOTO → STYLE_SELECT → VOICE → TEXT_POSITION → FORMAT_SELECT → GENERATING
```

Каждый пользователь имеет свое состояние, хранящееся в памяти (`states.user_data`).

### Добавление нового фильтра

1. Откройте `photo_styles.py`
2. Добавьте функцию фильтра:
```python
def my_filter(img):
    """My custom filter"""
    # Ваша логика
    return img
```
3. Добавьте в `apply_style()`:
```python
elif style_name == 'myfilter':
    return my_filter(img)
```
4. Добавьте в `config.py`:
```python
PHOTO_STYLES = {
    ...
    'myfilter': 'Мой фильтр'
}
```

### Изменение лимитов

В `config.py`:
```python
MAX_PHOTO_SIZE = 10 * 1024 * 1024      # 10 MB
MAX_VOICE_DURATION = 60                 # 60 секунд
MAX_TEXT_LENGTH = 200                   # 200 символов
```

---

## 🧪 Тестирование

Проект включает **186 тестов** для всех компонентов:

```bash
# Запуск всех тестов
python -m pytest tests/ -v

# С отчетом о покрытии
python -m pytest tests/ --cov=. --cov-report=html

# Конкретный файл
python -m pytest tests/test_config.py -v

# Через runner
python tests/run_tests.py
```

### Категории тестов
- ✅ TC001-TC017: Конфигурация
- ✅ TC018-TC033: Управление состояниями
- ✅ TC034-TC055: Фильтры фото
- ✅ TC056-TC080: Наложение текста
- ✅ TC081-TC095: Генерация видео
- ✅ TC096-TC115: Утилиты
- ✅ TC116-TC130: Интеграция
- ✅ TC131-TC159: Граничные случаи
- ✅ TC160-TC186: Невалидные входные данные

---

## 📦 Деплой (Production)

### Вариант 1: VPS/Облачный сервер

**Требования:**
- Ubuntu 20.04+ / Debian 10+
- 2 GB RAM минимум
- FFmpeg установлен
- Python 3.8+

**Шаги:**

```bash
# Обновление системы
sudo apt-get update && sudo apt-get upgrade -y

# Установка зависимостей
sudo apt-get install -y python3-pip python3-venv ffmpeg git

# Клонирование
git clone <ваш-репозиторий>
cd audiopostcardbot

# Настройка окружения
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Настройка .env
cp .env.example .env
nano .env  # Добавьте BOT_TOKEN

# Запуск через systemd (см. ниже)
```

**Systemd service** (`/etc/systemd/system/audiopostcardbot.service`):
```ini
[Unit]
Description=AudioPostcardBot
After=network.target

[Service]
Type=simple
User=botuser
WorkingDirectory=/home/botuser/audiopostcardbot
Environment=PATH=/home/botuser/audiopostcardbot/venv/bin
ExecStart=/home/botuser/audiopostcardbot/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable audiopostcardbot
sudo systemctl start audiopostcardbot
sudo systemctl status audiopostcardbot
```

### Вариант 2: Docker (простой)

```dockerfile
FROM python:3.11-slim

RUN apt-get update && apt-get install -y ffmpeg

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

```bash
docker build -t audiopostcardbot .
docker run -d --env-file .env --name postcardbot audiopostcardbot
```

### Вариант 3: Heroku

**Важно:** Heroku имеет ограничения:
- Временное хранилище (файлы удаляются)
- Ограничение по памяти (512 MB на free tier)
- MoviePy может не работать из-за отсутствия FFmpeg

**Лучше использовать VPS!**

---

## 🔍 Устранение неполадок

### ❌ "MoviePy Error: ffmpeg not found"
**Решение:** Установите FFmpeg и добавьте в PATH

### ❌ "Permission denied" при отправке видео
**Решение:** Проверьте права на папки `temp/` и `output/`
```bash
chmod 755 temp output
```

### ❌ "Timeout error" при отправке больших файлов
**Решение:** 
- Уменьшите `MAX_VOICE_DURATION` в `config.py`
- Уменьшите битрейт видео в `video_generator.py`

### ❌ Бот не отвечает
**Проверьте:**
1. BOT_TOKEN правильный?
2. Бот запущен? (`python main.py`)
3. Нет ли ошибок в консоли?
4. Проверьте логи

### ❌ Ошибки с PIL/Pillow
**Решение:**
```bash
pip install --upgrade Pillow
```

---

## 📊 Требования

### Минимальные
- Python 3.8+
- 1 GB RAM
- 500 MB дискового пространства
- FFmpeg

### Рекомендуемые
- Python 3.10+
- 2 GB RAM
- 2 GB дискового пространства
- SSD для быстрой генерации видео

---

## 🤝 Вклад в проект

Хотите улучшить бота? Отлично!

1. **Fork** репозитория
2. Создайте **branch** для фичи (`git checkout -b feature/amazing-feature`)
3. **Commit** изменения (`git commit -m 'Add amazing feature'`)
4. **Push** в branch (`git push origin feature/amazing-feature`)
5. Откройте **Pull Request**

**Что можно добавить:**
- 🎵 Поддержку музыки (не только голосовые)
- 🎨 Новые фильтры и стили
- 📝 Шаблоны текста
- ☁️ Облачное хранение (S3)
- 📊 Статистику использования
- 🌍 Мультиязычность

---

## 📄 Лицензия

Распространяется под лицензией MIT.  
См. файл [LICENSE](LICENSE) для подробностей.

---

## 👨‍💻 Автор

Создано с ❤️ для Telegram-сообщества

**Контакты:**
- Telegram: [@your_username](https://t.me/your_username)
- Email: your.email@example.com

---

## 🙏 Благодарности

- [pyTelegramBotAPI](https://github.com/eternnoir/pyTelegramBotAPI) — Python Telegram Bot API
- [MoviePy](https://github.com/Zulko/moviepy) — Video editing with Python
- [Pillow](https://python-pillow.org/) — Python Imaging Library
- [FFmpeg](https://ffmpeg.org/) — Complete solution for recording, converting and streaming audio and video

---

## ⚡ Быстрые ссылки

- 📚 [Документация pyTelegramBotAPI](https://pytba.readthedocs.io/)
- 🎬 [Документация MoviePy](https://zulko.github.io/moviepy/)
- 🖼️ [Документация Pillow](https://pillow.readthedocs.io/)
- 🤖 [Telegram Bot API](https://core.telegram.org/bots/api)

---

**🎉 Удачи в создании открыток!**