"""
Примеры использования VerticalShiftDetector для M5Stack UnitV2
"""

import cv2
from vertical_shift_detector import VerticalShiftDetector


def example_camera():
    """
    Пример 1: Определение смещения в реальном времени с веб-камеры
    """
    print("=" * 60)
    print("Пример 1: Определение смещения с веб-камеры")
    print("=" * 60)
    
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Ошибка: Не удалось открыть камеру")
        return
    
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    detector = VerticalShiftDetector(method='phase_correlation')
    
    reference_set = False
    frame_count = 0
    
    print("📷 Камера запущена")
    print("   Нажмите 'r' чтобы установить опорное изображение")
    print("   Нажмите 'q' чтобы выйти")
    print("-" * 60)
    
    try:
        while True:
            ret, frame = cap.read()
            
            if not ret:
                print("❌ Ошибка: Не удалось прочитать кадр")
                break
            
            frame_count += 1
            
            # Установить первый кадр как опорный
            if not reference_set:
                detector.set_reference(frame)
                reference_set = True
                print("✅ Опорное изображение установлено")
            
            # Определить смещение
            result = detector.detect_shift(frame)
            
            # Вывести результаты каждые 10 кадров
            if frame_count % 10 == 0:
                print(f"\n🎬 Кадр #{frame_count}")
                print(f"   ↕️  Вертикальное смещение: {result['shift']} пиксели")
                print(f"   📊 Уверенность: {result['confidence']:.3f}")
            
            # Нарисовать информацию на кадре
            display_frame = frame.copy()
            
            # Цвет для текста (зелёный если уверенность высокая)
            color = (0, 255, 0) if result['confidence'] > 0.5 else (0, 165, 255)
            
            cv2.putText(display_frame, 
                       f"Shift: {result['shift']} px",
                       (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX,
                       1,
                       color,
                       2)
            cv2.putText(display_frame,
                       f"Conf: {result['confidence']:.2f}",
                       (10, 70),
                       cv2.FONT_HERSHEY_SIMPLEX,
                       1,
                       color,
                       2)
            
            # Нарисовать линию смещения
            h = display_frame.shape[0]
            cv2.line(display_frame, (0, h//2), (display_frame.shape[1], h//2), (255, 0, 0), 1)
            if result['shift'] != 0:
                shift_y = h//2 + result['shift']
                cv2.line(display_frame, (0, shift_y), (display_frame.shape[1], shift_y), color, 2)
            
            cv2.imshow('Vertical Shift Detection', display_frame)
            
            # Обработка клавиш
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("\n👋 Выход...")
                break
            elif key == ord('r'):
                detector.set_reference(frame)
                print("✅ Опорное изображение переустановлено")
    
    except KeyboardInterrupt:
        print("\n⚠️  Прервано пользователем")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("✅ Камера освобождена")


def example_images(reference_path, test_path):
    """
    Пример 2: Определение смещения между двумя изображениями
    
    Args:
        reference_path: Путь к опорному изображению
        test_path: Путь к тестовому изображению
    """
    print("=" * 60)
    print("Пример 2: Определение смещения между двумя изображениями")
    print("=" * 60)
    
    detector = VerticalShiftDetector(reference_image=reference_path)
    
    test_image = cv2.imread(test_path)
    if test_image is None:
        print(f"❌ Ошибка: Не удалось открыть {test_path}")
        return
    
    print(f"📁 Опорное изображение: {reference_path}")
    print(f"📁 Тестовое изображение: {test_path}")
    print("-" * 60)
    
    methods = ['correlation', 'phase_correlation', 'feature_based']
    
    for method in methods:
        detector.method = method
        result = detector.detect_shift(test_image)
        print(f"\n🔧 Метод: {method.upper()}")
        print(f"   ↕️  Смещение: {result['shift']} пиксели")
        print(f"   📊 Уверенность: {result['confidence']:.3f}")
        if 'num_matches' in result:
            print(f"   🎯 Совпадений: {result['num_matches']}")


def example_comparison():
    """
    Пример 3: Сравнение всех методов в реальном времени
    """
    print("=" * 60)
    print("Пример 3: Сравнение методов обнаружения")
    print("=" * 60)
    
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Ошибка: Не удалось открыть камеру")
        return
    
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    # Создать детекторы для каждого метода
    detectors = {
        'correlation': VerticalShiftDetector(method='correlation'),
        'phase_corr': VerticalShiftDetector(method='phase_correlation'),
        'feature': VerticalShiftDetector(method='feature_based')
    }
    
    reference_set = False
    frame_count = 0
    
    print("📷 Камера запущена")
    print("   Нажмите 'r' чтобы установить опорное изображение")
    print("   Нажмите 'q' чтобы выйти")
    print("-" * 60)
    
    try:
        while True:
            ret, frame = cap.read()
            
            if not ret:
                break
            
            frame_count += 1
            
            # Установить первый кадр как опорный
            if not reference_set:
                for detector in detectors.values():
                    detector.set_reference(frame)
                reference_set = True
                print("✅ Опорное изображение установлено")
            
            # Определить смещение всеми методами
            results = {name: det.detect_shift(frame) for name, det in detectors.items()}
            
            # Вывести результаты
            if frame_count % 20 == 0:
                print(f"\n🎬 Кадр #{frame_count}")
                for name, result in results.items():
                    print(f"   {name:15} | Shift: {result['shift']:4} px | Conf: {result['confidence']:.3f}")
            
            # Создать композитный результат
            display_frame = frame.copy()
            y_offset = 30
            colors = [(0, 255, 0), (0, 255, 255), (255, 0, 0)]
            
            for (name, result), color in zip(results.items(), colors):
                text = f"{name}: {result['shift']} px (conf: {result['confidence']:.2f})"
                cv2.putText(display_frame, text, (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                y_offset += 40
            
            cv2.imshow('Method Comparison', display_frame)
            
            # Обработка клавиш
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                print("\n👋 Выход...")
                break
            elif key == ord('r'):
                for detector in detectors.values():
                    detector.set_reference(frame)
                print("✅ Опорное изображение переустановлено")
    
    except KeyboardInterrupt:
        print("\n⚠️  Прервано пользователем")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("✅ Камера освобождена")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 2:
        # Использование: python example_vertical_shift.py reference.jpg test.jpg
        example_images(sys.argv[1], sys.argv[2])
    else:
        # По умолчанию - основной пример с камеры
        example_camera()
        
        # Раскомментируйте для сравнения методов:
        # example_comparison()