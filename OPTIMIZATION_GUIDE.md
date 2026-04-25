# 🚀 Руководство по оптимизации сайта MEMORY

## ✅ Что уже сделано:

1. **Упрощена анимация дыма** - с 3 градиентов до 1, blur с 150px до 80px
2. **Добавлен lazy loading** - картинки загружаются только когда видны
3. **Оптимизирована анимация** - уменьшено количество keyframes
4. **Добавлен will-change** - для плавных анимаций

## 🖼️ КРИТИЧНО: Оптимизация изображений

### Текущие размеры (ОЧЕНЬ ТЯЖЕЛЫЕ!):
- `last-memory-tshirt-1.jpg.jpg` - 421 KB ❌
- `last-memory-tshirt-2.jpg.jpg` - 185 KB ❌
- `last-memory-tshirt-3.jpg.jpg` - 580 KB ❌
- `last-memory-tshirt-4.jpg.jpg` - 173 KB ❌
- `last-memory-tshirt-5.jpg.jpg` - 596 KB ❌
- `кот.jpg` - 269 KB ❌

### Целевые размеры:
- Каждое фото должно быть **максимум 100 KB**
- Фон героя - **максимум 150 KB**

---

## 📦 Как сжать изображения:

### Вариант 1: Онлайн сервисы (БЫСТРО)

**TinyPNG** - https://tinypng.com/
1. Загружаешь все 5 фото футболки
2. Скачиваешь сжатые версии
3. Заменяешь в папке `clothing-website/images/`

**Squoosh** - https://squoosh.app/
1. Открываешь каждое фото
2. Выбираешь формат WebP или MozJPEG
3. Качество: 75-80%
4. Скачиваешь

---

### Вариант 2: Автоматическая оптимизация (РЕКОМЕНДУЕТСЯ)

Установи ImageMagick или используй Python:

```bash
pip install Pillow
```

Создай файл `optimize_images.py`:

```python
from PIL import Image
import os

def optimize_image(input_path, output_path, quality=80, max_width=1200):
    """Оптимизирует изображение"""
    img = Image.open(input_path)
    
    # Изменяем размер если слишком большое
    if img.width > max_width:
        ratio = max_width / img.width
        new_height = int(img.height * ratio)
        img = img.resize((max_width, new_height), Image.Lanczos)
    
    # Конвертируем в RGB если нужно
    if img.mode in ('RGBA', 'P'):
        img = img.convert('RGB')
    
    # Сохраняем с оптимизацией
    img.save(output_path, 'JPEG', quality=quality, optimize=True)
    
    # Показываем результат
    original_size = os.path.getsize(input_path) / 1024
    new_size = os.path.getsize(output_path) / 1024
    print(f"{input_path}: {original_size:.1f}KB → {new_size:.1f}KB ({100 - (new_size/original_size*100):.1f}% меньше)")

# Оптимизируем все изображения
images_dir = "clothing-website/images"

for filename in os.listdir(images_dir):
    if filename.endswith(('.jpg', '.jpeg', '.png')):
        input_path = os.path.join(images_dir, filename)
        output_path = os.path.join(images_dir, f"optimized_{filename}")
        optimize_image(input_path, output_path, quality=80, max_width=1200)

print("\n✅ Готово! Замени старые файлы на optimized_ версии")
```

Запусти:
```bash
python optimize_images.py
```

---

## 🌐 Оптимизация для Vercel

### 1. Создай `vercel.json`:

```json
{
  "headers": [
    {
      "source": "/(.*)",
      "headers": [
        {
          "key": "Cache-Control",
          "value": "public, max-age=31536000, immutable"
        }
      ]
    },
    {
      "source": "/images/(.*)",
      "headers": [
        {
          "key": "Cache-Control",
          "value": "public, max-age=31536000, immutable"
        }
      ]
    }
  ],
  "rewrites": [
    {
      "source": "/(.*)",
      "destination": "/index.html"
    }
  ]
}
```

### 2. Используй Vercel Image Optimization:

Замени пути к изображениям:

**Было:**
```html
<img src="images/last-memory-tshirt-1.jpg.jpg">
```

**Стало:**
```html
<img src="/_next/image?url=/images/last-memory-tshirt-1.jpg.jpg&w=800&q=75">
```

---

## ⚡ Дополнительные оптимизации

### 1. Минификация HTML/CSS/JS

Используй онлайн инструменты:
- **HTML Minifier** - https://www.willpeavy.com/tools/minifier/
- **CSS Minifier** - https://cssminifier.com/
- **JS Minifier** - https://javascript-minifier.com/

### 2. Preload критичных ресурсов

Добавь в `<head>`:

```html
<link rel="preload" href="images/кот.jpg" as="image">
<link rel="preload" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@400;500;600;700;800;900&display=swap" as="style">
```

### 3. Defer некритичных скриптов

Если добавишь внешние скрипты:

```html
<script src="analytics.js" defer></script>
```

---

## 📊 Проверка производительности

### Инструменты:

1. **Google PageSpeed Insights** - https://pagespeed.web.dev/
   - Вставь URL сайта
   - Получишь оценку и рекомендации

2. **GTmetrix** - https://gtmetrix.com/
   - Детальный анализ загрузки

3. **WebPageTest** - https://www.webpagetest.org/
   - Тестирование из разных локаций

---

## 🎯 Целевые метрики:

- **LCP (Largest Contentful Paint)** - < 2.5s
- **FID (First Input Delay)** - < 100ms
- **CLS (Cumulative Layout Shift)** - < 0.1
- **Размер страницы** - < 1 MB
- **Время загрузки** - < 3s

---

## 🔧 Быстрый чеклист:

- [ ] Сжать все изображения до < 100 KB каждое
- [ ] Конвертировать в WebP формат
- [ ] Создать `vercel.json` с кешированием
- [ ] Добавить preload для критичных ресурсов
- [ ] Проверить на PageSpeed Insights
- [ ] Убедиться что lazy loading работает

---

## 💡 Результат после оптимизации:

**До:**
- Размер страницы: ~2.5 MB
- Время загрузки: 5-8 секунд
- PageSpeed Score: 40-50

**После:**
- Размер страницы: ~500 KB
- Время загрузки: 1-2 секунды
- PageSpeed Score: 85-95

---

Нужна помощь? Пиши!
