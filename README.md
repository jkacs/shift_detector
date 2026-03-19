# Shift Detector

Определение величины вертикального смещения изображения для M5Stack UnitV2

## 📋 Содержание

- [Описание](#-описание)
- [Требования](#-требования)
- [Установка](#-установка)
- [Быстрый старт](#-быстрый-старт)
- [Документация](#-документация)
- [Примеры](#-примеры)
- [Лицензия](#-лицензия)

---

## 🎯 Описание

**Shift Detector** - это библиотека на Python для определения вертикального смещения изображений на камере M5Stack UnitV2.

### Ключевые особенности

✨ **Три метода обнаружения:**
- Кросс-корреляция (быстро)
- Фазовая корреляция (точно)
- Сопоставление признаков (очень точно)

⚡ **Оптимизировано для:**
- M5Stack UnitV2
- Встроенные системы
- Работа в реальном времени

📊 **Результаты в формате JSON**

🔧 **Легко интегрируется**

---

## 📦 Требования

- Python 3.6+
- OpenCV 4.0+
- NumPy

---

## 🚀 Установка

### Через pip (когда опубликуем)

```bash
pip install shift_detector
```

### Локально

```bash
git clone https://github.com/jkacs/shift_detector.git
cd shift_detector
pip install -r requirements.txt
```

---

## 🚀 Быстрый старт

### Основной пример

```python
from vertical_shift_detector import VerticalShiftDetector
import cv2

# Инициализировать
detector = VerticalShiftDetector(method='phase_correlation')

# Открыть камеру
cap = cv2.VideoCapture(0)
ret, frame = cap.read()
detector.set_reference(frame)

# Обработать кадры
while True:
    ret, frame = cap.read()
    result = detector.detect_shift(frame)
    
    print(f"Смещение: {result['shift']} px")
    print(f"Уверенность: {result['confidence']:.3f}")
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
```

---

## 📚 Документация

Полная документация доступна в файле **[VERTICAL_SHIFT_DETECTION.md](VERTICAL_SHIFT_DETECTION.md)**

### Основные темы

- [Методы обнаружения](VERTICAL_SHIFT_DETECTION.md#-методы-обнаружения)
- [API справка](VERTICAL_SHIFT_DETECTION.md#-api-справка)
- [Советы и рекомендации](VERTICAL_SHIFT_DETECTION.md#-советы-и-рекомендации)
- [Примеры](VERTICAL_SHIFT_DETECTION.md#-примеры-результатов)

---

## 📝 Примеры

### 1. Работа с веб-камерой

```bash
python example_vertical_shift.py
```

**Управление:**
- `r` - переустановить опорный кадр
- `q` - выход

### 2. Сравнение двух изображений

```bash
python example_vertical_shift.py reference.jpg test.jpg
```

### 3. Сравнение всех методов

Отредактируйте `example_vertical_shift.py` и запустите функцию `example_comparison()`.

---

## 🔧 Основной API

```python
from vertical_shift_detector import VerticalShiftDetector

# Инициализировать детектор
detector = VerticalShiftDetector(method='phase_correlation')

# Установить опорное изображение
detector.set_reference(reference_frame)

# Определить смещение
result = detector.detect_shift(frame)

# Результат содержит:
# - shift: величина смещения в пиксели (int)
# - confidence: уверенность 0-1 (float)
# - method: используемый метод (str)
```

---

## 📊 Сравнение методов

| Метод | Скорость | Точность | Память | Рекомендуется |
|-------|----------|----------|--------|---------------|
| Кросс-корреляция | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ | Быстро |
| Фазовая корреляция | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | **По умолчанию** |
| Сопоставление признаков | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐ | Точность |

---

## 🤔 FAQ

### Какой метод выбрать?

Для M5Stack UnitV2 рекомендуется **phase_correlation** - хороший баланс между точностью и скоростью.

### Как улучшить точность?

1. Используйте `method='feature_based'`
2. Убедит��сь, что опорное изображение установлено правильно
3. Проверьте уверенность `confidence` в результате

### Можно ли использовать на слабых устройствах?

Да! Используйте `method='correlation'` для максимальной скорости.

---

## 🐛 Отчеты об ошибках

Найдете баг? [Создайте Issue](https://github.com/jkacs/shift_detector/issues)

Пожалуйста укажите:
- Что вы делали
- Какой была ошибка
- Версии Python, OpenCV
- Ваше устройство/OS

---

## 📄 Лицензия

MIT License © 2026 jkacs

Полный текст лицензии см. в файле [LICENSE](LICENSE)

---

## 🙏 Спасибо

Спасибо за использование Shift Detector!

---

**Версия:** 1.0.0  
**Статус:** Стабильный  
**Последнее обновление:** 2026-03-19