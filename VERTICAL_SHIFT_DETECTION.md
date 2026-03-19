# M5Stack UnitV2 Vertical Image Shift Detection Guide

## 🎯 Описание

Библиотека для определения величины **вертикального смещения** стандартного изображения на M5Stack UnitV2 камере.

Поддерживает три метода обнаружения:
- **Кросс-корреляция** (быстро, среднего качества)
- **Фазовая корреляция** (среднее, высокое качество)
- **Сопоставление признаков** (медленно, очень высокое качество)

---

## 📦 Требования

```bash
pip install opencv-python numpy
```

---

## 🚀 Быстрый старт

### Основной пример - работа с веб-камерой

```python
from vertical_shift_detector import VerticalShiftDetector
import cv2

# Инициализировать детектор
detector = VerticalShiftDetector(method='phase_correlation')

# Открыть камеру
cap = cv2.VideoCapture(0)

ret, first_frame = cap.read()
detector.set_reference(first_frame)  # Установить опорный кадр

while True:
    ret, frame = cap.read()
    
    # Определить смещение
    result = detector.detect_shift(frame)
    
    print(f"Смещение: {result['shift']} пиксели")
    print(f"Уверенность: {result['confidence']:.3f}")
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
```

### Сравнение двух изображений

```python
from vertical_shift_detector import VerticalShiftDetector
import cv2

detector = VerticalShiftDetector(reference_image='reference.jpg')

test_image = cv2.imread('test.jpg')
result = detector.detect_shift(test_image)

print(f"Смещение: {result['shift']} пиксели")
print(f"Уверенность: {result['confidence']:.3f}")
```

---

## 📊 Методы обнаружения

### 1. Кросс-корреляция (Correlation)

**Описание:** Простой метод на основе прямого сравнения интенсивностей пикселей.

**Преимущества:**
- ✅ Очень быстро
- ✅ Просто в реализации

**Недостатки:**
- ❌ Чувствителен к шуму
- ❌ Низкая точность при сложных изменениях

**Использование:**
```python
detector = VerticalShiftDetector(method='correlation')
result = detector.detect_shift(frame)
```

---

### 2. Фазовая корреляция (Phase Correlation)

**Описание:** Использует FFT для определения смещения в частотной области.

**Преимущества:**
- ✅ Высокая точность
- ✅ Устойчива к изменениям яркости
- ✅ Быстрее, чем признаки

**Недостатки:**
- ❌ Требует похожих структур в изображениях
- ❌ Может быть нестабильна при сильных трансформациях

**Использование:**
```python
detector = VerticalShiftDetector(method='phase_correlation')
result = detector.detect_shift(frame)
```

**Рекомендуется для:** M5Stack UnitV2 в большинстве случаев

---

### 3. Сопоставление признаков (Feature-Based)

**Описание:** Обнаруживает локальные признаки (ORB) и сопоставляет их между изображениями.

**Преимущества:**
- ✅ Очень точно
- ✅ Устойчива к различным трансформациям
- ✅ Работает при частичных совпадениях

**Недостатки:**
- ❌ Медленнее всех
- ❌ Требует достаточно деталей в изображении

**Использование:**
```python
detector = VerticalShiftDetector(method='feature_based')
result = detector.detect_shift(frame)
```

**Рекомендуется для:** Высокоточное определение смещения при наличии вычислительной мощности

---

## 🔧 API Справка

### Класс VerticalShiftDetector

#### `__init__(reference_image=None, method='correlation')`

Инициализировать детектор.

**Параметры:**
- `reference_image` (str или np.ndarray, опционально): Опорное изображение
- `method` (str): Метод - 'correlation', 'phase_correlation', или 'feature_based'

```python
detector = VerticalShiftDetector(method='phase_correlation')
```

---

#### `set_reference(image_path_or_array)`

Установить или обновить опорное изображение.

**Параметры:**
- `image_path_or_array` (str или np.ndarray): Путь к файлу или изображение

```python
detector.set_reference('reference.jpg')
# или
detector.set_reference(frame)
```

---

#### `detect_shift(frame)`

Определить смещение для входного изображения.

**Параметры:**
- `frame` (np.ndarray): Входное изображение

**Возвращает:** dict с ключами:
- `shift` (int): Величина вертикального смещения в пиксели
- `confidence` (float): Уверенность 0-1
- `method` (str): Используемый метод
- Дополнительные поля в зависимости от метода

```python
result = detector.detect_shift(frame)
print(f"Смещение: {result['shift']} px")
print(f"Уверенность: {result['confidence']:.3f}")
```

---

#### `get_shift_json(frame)`

Получить результат в формате JSON.

**Параметры:**
- `frame` (np.ndarray): Входное изображение

**Возвращает:** str (JSON)

```python
json_result = detector.get_shift_json(frame)
print(json_result)
```

---

## 📈 Примеры результатов

### Успешное определение смещения

```
Кадр #10
Вертикальное смещение: 15 пиксели
Уверенность: 0.847
```

### JSON формат

```json
{
  "shift": 15,
  "confidence": 0.847,
  "method": "phase_correlation"
}
```

---

## 💡 Советы и рекомендации

### Выбор метода

| Ситуация | Рекомендуемый метод |
|----------|-------------------|
| Работа с веб-камерой в реальном времени | `phase_correlation` |
| Быстрое определение смещения | `correlation` |
| Высокоточное определение | `feature_based` |
| M5Stack UnitV2 с ограниченными ресурсами | `correlation` |

### Оптимизация производительности

1. **Уменьшить размер изображения**
   ```python
   frame = cv2.resize(frame, (320, 240))
   result = detector.detect_shift(frame)
   ```

2. **Использовать кэширование опорного изображения**
   ```python
   detector.set_reference(reference_frame)  # Делать один раз
   ```

3. **Обновлять опорное изображение при необходимости**
   ```python
   if result['shift'] == 0:  # Стабильное положение
       detector.set_reference(frame)
   ```

### Обработка ошибок

```python
result = detector.detect_shift(frame)

if 'error' in result:
    print(f"Ошибка: {result['error']}")
else:
    print(f"Смещение: {result['shift']} px")
```

---

## 🔍 Отладка

### Визуализация смещения

```python
import cv2

result = detector.detect_shift(frame)
shift = result['shift']

display_frame = frame.copy()

# Нарисовать линию опорного положения
h = display_frame.shape[0]
cv2.line(display_frame, (0, h//2), (display_frame.shape[1], h//2), (255, 0, 0), 1)

# Нарисовать линию текущего положения
if shift != 0:
    shift_y = h//2 + shift
    cv2.line(display_frame, (0, shift_y), (display_frame.shape[1], shift_y), (0, 255, 0), 2)

cv2.imshow('Shift Visualization', display_frame)
```

### Проверка уверенности

```python
result = detector.detect_shift(frame)

if result['confidence'] > 0.7:
    print(f"✅ Надежное определение: {result['shift']} px")
elif result['confidence'] > 0.5:
    print(f"⚠️  Среднее определение: {result['shift']} px")
else:
    print(f"❌ Ненадежное определение: {result['shift']} px")
```

---

## 📝 Примеры использования

### Пример 1: Простая работа с камерой

```bash
python example_vertical_shift.py
```

### Пример 2: Сравнение двух изображений

```bash
python example_vertical_shift.py reference.jpg test.jpg
```

### Пример 3: Сравнение методов

Отредактируйте `example_vertical_shift.py` и раскомментируйте:
```python
example_comparison()
```

---

## 🐛 Известные проблемы и решения

### Проблема: Большие ошибки смещения

**Причина:** Изображения имеют разные размеры или слабо похожи

**Решение:**
```python
# Убедиться, что размеры совпадают
detector.set_reference(cv2.resize(reference, (640, 480)))
```

### Проблема: Низкая уверенность

**Причина:** Недостаточно деталей в изображении

**Решение:**
```python
# Использовать более эффективный метод
detector.method = 'feature_based'
```

---

## 🤝 Вклад

Если вы нашли ошибку или у вас есть улучшения, создайте Issue!

---

## 📄 Лицензия

MIT License - используйте свободно!

---

## 📚 Дополнительные ресурсы

- [OpenCV документация](https://docs.opencv.org/)
- [M5Stack UnitV2](https://docs.m5stack.com/en/unit/unitv2)
- [Фазовая корреляция](https://en.wikipedia.org/wiki/Phase_correlation)

---

**Версия:** 1.0.0  
**Последнее обновление:** 2026-03-19  
**Язык:** Python 3.6+