# Media Downloader — Django Backend

## Ishga tushirish

### 1. Virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
```

### 2. Paketlarni o'rnatish
```bash
pip install -r requirements.txt
```

### 3. .env fayl yaratish
```bash
cp env.example .env
```

### 4. Migratsiyalar
```bash
python manage.py migrate
```

### 5. (Ixtiyoriy) Admin foydalanuvchi
```bash
python manage.py createsuperuser
```

### 6. Ishga tushirish
```bash
python manage.py runserver
```

Backend `http://localhost:8000` da ishlaydi.

---

## API

### POST /api/check/
```json
{
  "url": "https://youtube.com/watch?v=..."
}
```

**Javob:**
```json
{
  "title": "Video nomi",
  "thumbnail": "https://...",
  "is_story": false,
  "story_file_url": null,
  "mp4_formats": [
    {"quality": "1080p", "label": "MP4 1080p", "url": "https://..."},
    {"quality": "720p",  "label": "MP4 720p",  "url": "https://..."}
  ],
  "m3u8_formats": [
    {"quality": "1080p", "label": "M3U8 1080p", "url": "https://..."}
  ]
}
```

Instagram Story bo'lsa — video serverga yuklanadi va `story_file_url` da serverdan yuklab olish havolasi qaytariladi.
