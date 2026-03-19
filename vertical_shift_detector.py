"""
M5Stack UnitV2 Vertical Shift Detection

Определяет величину вертикального смещения изображения относительно опорного.
Использует cross-correlation для вычисления сдвига.

Использование:
    python vertical_shift_detector.py
"""

import cv2
import numpy as np
import json


class VerticalShiftDetector:
    """
    Класс для определения вертикального смещения изображения.
    """
    
    def __init__(self, reference_image=None, method='correlation'):
        """
        Инициализация детектора смещения.
        
        Args:
            reference_image: Опорное изображение (путь или numpy array)
            method: Метод обнаружения ('correlation', 'phase_correlation', 'feature_based')
        """
        self.reference = None
        self.reference_gray = None
        self.method = method
        
        if reference_image is not None:
            self.set_reference(reference_image)
    
    def set_reference(self, image_path_or_array):
        """
        Установить опорное изображение.
        
        Args:
            image_path_or_array: Путь к файлу или numpy array
        """
        if isinstance(image_path_or_array, str):
            self.reference = cv2.imread(image_path_or_array)
        else:
            self.reference = image_path_or_array.copy()
        
        self.reference_gray = cv2.cvtColor(self.reference, cv2.COLOR_BGR2GRAY)
    
    def detect_shift_correlation(self, frame):
        """
        Определить смещение используя кросс-корреляцию.
        
        Args:
            frame: Входное изображение
            
        Returns:
            dict: {'shift': смещение в пиксели, 'confidence': надежность 0-1}
        """
        if self.reference_gray is None:
            return {'shift': 0, 'confidence': 0, 'error': 'Reference not set'}
        
        frame_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Убедиться, что изображения одинакового размера
        if frame_gray.shape != self.reference_gray.shape:
            frame_gray = cv2.resize(frame_gray, 
                                   (self.reference_gray.shape[1], 
                                    self.reference_gray.shape[0]))
        
        # Кросс-корреляция по столбцам (вертикальное смещение)
        correlation = np.zeros(frame_gray.shape[0])
        
        for row in range(frame_gray.shape[0]):
            # Сравниваем каждую строку
            correlation[row] = np.sum(
                self.reference_gray[row, :] * frame_gray[row, :]
            )
        
        # Найти минимум (максимальное различие в положении)
        shift = np.argmax(correlation) - frame_gray.shape[0] // 2
        
        # Вычислить уверенность
        max_corr = np.max(correlation)
        mean_corr = np.mean(correlation)
        confidence = (max_corr - mean_corr) / (max_corr + 1e-6)
        
        return {
            'shift': int(shift),
            'confidence': float(confidence),
            'method': 'correlation'
        }
    
    def detect_shift_phase_correlation(self, frame):
        """
        Определить смещение используя фазовую корреляцию (более точно).
        
        Args:
            frame: Входное изображение
            
        Returns:
            dict: {'shift': смещение в пиксели, 'confidence': надежность}
        """
        if self.reference_gray is None:
            return {'shift': 0, 'confidence': 0, 'error': 'Reference not set'}
        
        frame_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Убедиться, что изображения одинакового размера
        if frame_gray.shape != self.reference_gray.shape:
            frame_gray = cv2.resize(frame_gray,
                                   (self.reference_gray.shape[1],
                                    self.reference_gray.shape[0]))
        
        # Использовать OpenCV встроенную фазовую корреляцию
        # для вертикального смещения
        
        # Вычислить FFT
        ref_fft = np.fft.fft2(self.reference_gray.astype(np.float32))
        frame_fft = np.fft.fft2(frame_gray.astype(np.float32))
        
        # Вычислить кросс-спектр
        cross_spectrum = (ref_fft * np.conj(frame_fft))
        cross_spectrum_norm = cross_spectrum / (np.abs(cross_spectrum) + 1e-6)
        
        # Обратное FFT
        correlation = np.fft.ifft2(cross_spectrum_norm)
        correlation = np.abs(correlation)
        
        # Найти пик в вертикальном направлении
        row_correlation = np.sum(correlation, axis=1)
        shift = np.argmax(row_correlation) - len(row_correlation) // 2
        
        # Вычислить уверенность
        max_val = np.max(row_correlation)
        mean_val = np.mean(row_correlation)
        confidence = (max_val - mean_val) / (max_val + 1e-6)
        
        return {
            'shift': int(shift),
            'confidence': float(confidence),
            'method': 'phase_correlation'
        }
    
    def detect_shift_feature_based(self, frame):
        """
        Определить смещение используя сопоставление признаков (ORB).
        
        Args:
            frame: Входное изображение
            
        Returns:
            dict: {'shift': смещение в пиксели, 'confidence': надежность}
        """
        if self.reference_gray is None:
            return {'shift': 0, 'confidence': 0, 'error': 'Reference not set'}
        
        frame_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Инициализировать ORB детектор
        orb = cv2.ORB_create(nfeatures=500)
        
        # Найти ключевые точки и дескрипторы
        kp1, des1 = orb.detectAndCompute(self.reference_gray, None)
        kp2, des2 = orb.detectAndCompute(frame_gray, None)
        
        if des1 is None or des2 is None:
            return {'shift': 0, 'confidence': 0, 'error': 'No features found'}
        
        # Использовать BFMatcher для сопоставления
        bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        matches = bf.match(des1, des2)
        matches = sorted(matches, key=lambda x: x.distance)
        
        if len(matches) < 5:
            return {'shift': 0, 'confidence': 0, 'error': 'Not enough matches'}
        
        # Получить вертикальные смещения из совпадающих точек
        shifts = []
        for match in matches[:20]:  # Использовать топ 20 совпадений
            pt1 = kp1[match.queryIdx].pt
            pt2 = kp2[match.trainIdx].pt
            # Вертикальное смещение (разница в y-координате)
            shift = int(pt2[1] - pt1[1])
            shifts.append(shift)
        
        if not shifts:
            return {'shift': 0, 'confidence': 0}
        
        # Вычислить среднее и медиану
        shift_median = int(np.median(shifts))
        confidence = 1.0 - (np.std(shifts) / (np.abs(shift_median) + 1))
        confidence = max(0, min(1, confidence))
        
        return {
            'shift': shift_median,
            'confidence': float(confidence),
            'num_matches': len(matches),
            'method': 'feature_based'
        }
    
    def detect_shift(self, frame):
        """
        Определить смещение используя выбранный метод.
        
        Args:
            frame: Входное изображение
            
        Returns:
            dict: Результаты обнаружения смещения
        """
        if self.method == 'correlation':
            return self.detect_shift_correlation(frame)
        elif self.method == 'phase_correlation':
            return self.detect_shift_phase_correlation(frame)
        elif self.method == 'feature_based':
            return self.detect_shift_feature_based(frame)
        else:
            return {'shift': 0, 'confidence': 0, 'error': 'Unknown method'}
    
    def get_shift_json(self, frame):
        """
        Получить результат обнаружения в формате JSON.
        
        Args:
            frame: Входное изображение
            
        Returns:
            str: JSON строка с результатами
        """
        result = self.detect_shift(frame)
        return json.dumps(result, ensure_ascii=False, indent=2)