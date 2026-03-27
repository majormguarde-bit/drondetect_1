#!/usr/bin/env python3
"""
Drone Detector - SDR-based drone signal detection system
Для Raspberry Pi + RTL-SDR

Частоты детектирования:
- 433 MHz: Пульты управления, телеметрия
- 868 MHz: Европейские пульты
- 915 MHz: Американские пульты
- 2.4 GHz: WiFi-подобные сигналы, DJI
- 5.8 GHz: FPV-видео
"""

import numpy as np
import time
import json
import logging
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional, Callable
from collections import deque
import threading
import signal
import sys

# Для RTL-SDR (установите: pip install pyrtlsdr)
try:
    from rtlsdr import RtlSdr
    SDR_AVAILABLE = True
except ImportError:
    SDR_AVAILABLE = False
    print("Warning: pyrtlsdr not installed. Running in simulation mode.")

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# КОНФИГУРАЦИЯ ЧАСТОТ ДРОНОВ
# ============================================================================

@dataclass
class FrequencyBand:
    """Диапазон частот для мониторинга"""
    name: str
    center_freq: float  # Hz
    bandwidth: float    # Hz
    threshold: float    # dB выше шума для детектирования
    description: str
    drone_types: List[str]


DRONE_FREQUENCIES = {
    # Пульты управления и телеметрия
    '433_control': FrequencyBand(
        name="433 MHz Control",
        center_freq=433.92e6,
        bandwidth=2e6,
        threshold=15,
        description="Пульты управления дронов (ISM)",
        drone_types=["Cheerson CX-20", "Syma X5", "Hubsan", "Generic RC"]
    ),
    '868_control': FrequencyBand(
        name="868 MHz Control",
        center_freq=868.0e6,
        bandwidth=2e6,
        threshold=15,
        description="Европейские пульты управления",
        drone_types=["DJI (EU)", "Parrot", "Professional drones"]
    ),
    '915_control': FrequencyBand(
        name="915 MHz Control",
        center_freq=915.0e6,
        bandwidth=2e6,
        threshold=15,
        description="Американские пульты управления",
        drone_types=["DJI (US)", "Autel", "Skydio"]
    ),
    # Видео и данные
    '24_data': FrequencyBand(
        name="2.4 GHz Data",
        center_freq=2.44e9,
        bandwidth=20e6,
        threshold=12,
        description="WiFi-подобные сигналы, DJI OcuSync",
        drone_types=["DJI Mavic", "DJI Phantom", "DJI Mini", "Parrot Anafi"]
    ),
    '58_video': FrequencyBand(
        name="5.8 GHz Video",
        center_freq=5.8e9,
        bandwidth=10e6,
        threshold=18,
        description="FPV-видеопередатчики",
        drone_types=["FPV Racing", "DJI FPV", "FatShark", "ImmersionRC"]
    ),
    # GPS L1 (для детектирования спуфинга)
    'gps_l1': FrequencyBand(
        name="GPS L1",
        center_freq=1.57542e9,
        bandwidth=2.046e6,
        threshold=20,
        description="GPS сигналы (детектирование аномалий)",
        drone_types=["Any drone with GPS"]
    ),
}


# ============================================================================
# СИГНАТУРЫ ДРОНОВ
# ============================================================================

DRONE_SIGNATURES = {
    'DJI': {
        'frequencies': [2.412e9, 2.437e9, 2.462e9, 2.484e9],
        'pattern': 'burst',  # импульсный характер
        'burst_duration_ms': (10, 100),
        'interval_ms': (50, 500),
    },
    'FPV_5G8': {
        'frequencies': [5.725e9, 5.745e9, 5.765e9, 5.785e9, 5.805e9, 5.825e9, 5.845e9, 5.865e9],
        'pattern': 'continuous',  # непрерывная передача видео
        'expected_bandwidth': (10e6, 30e6),
    },
    'LORA_TELEMETRY': {
        'frequencies': [433.0e6, 868.0e6, 915.0e6],
        'pattern': 'sporadic',  # редкие пакеты телеметрии
        'burst_duration_ms': (50, 500),
    }
}


# ============================================================================
# КЛАСС ДЕТЕКЦИИ ДРОНА
# ============================================================================

@dataclass
class DroneDetection:
    """Результат детектирования дрона"""
    timestamp: str
    frequency_band: str
    frequency_mhz: float
    signal_strength_db: float
    confidence: float  # 0.0 - 1.0
    drone_type: str
    duration_ms: float
    raw_data: Optional[Dict] = None

    def to_dict(self) -> dict:
        return asdict(self)


class SignalAnalyzer:
    """Анализатор RF-сигналов"""

    def __init__(self, sample_rate: float = 2.048e6):
        self.sample_rate = sample_rate
        self.noise_floor = None
        self.calibration_samples = 100

    def calculate_power_spectrum(self, samples: np.ndarray) -> tuple:
        """Вычисление спектра мощности"""
        # FFT для получения спектра
        fft_result = np.fft.fft(samples)
        freqs = np.fft.fftfreq(len(samples), 1/self.sample_rate)

        # Мощность в dB
        power = np.abs(fft_result) ** 2
        power_db = 10 * np.log10(power + 1e-10)

        # Только положительные частоты
        positive_mask = freqs >= 0
        return freqs[positive_mask], power_db[positive_mask]

    def detect_peaks(self, power_db: np.ndarray, threshold_db: float = 15) -> np.ndarray:
        """Детектирование пиков выше порога"""
        if self.noise_floor is None:
            self.noise_floor = np.median(power_db)

        threshold = self.noise_floor + threshold_db
        peaks = np.where(power_db > threshold)[0]
        return peaks

    def calibrate_noise_floor(self, samples_list: List[np.ndarray]):
        """Калибровка уровня шума"""
        noise_levels = []
        for samples in samples_list:
            _, power_db = self.calculate_power_spectrum(samples)
            noise_levels.append(np.median(power_db))
        self.noise_floor = np.median(noise_levels)
        logger.info(f"Noise floor calibrated: {self.noise_floor:.2f} dB")

    def analyze_signal_pattern(self, samples: np.ndarray) -> Dict:
        """Анализ паттерна сигнала"""
        # Энергия сигнала
        energy = np.sum(np.abs(samples) ** 2)

        # Пиковая мощность
        peak_power = np.max(np.abs(samples) ** 2)

        # Отношение пиковой к средней (характеристика модуляции)
        crest_factor = peak_power / (energy / len(samples)) if energy > 0 else 0

        # Оценка полосы сигнала
        freqs, power_db = self.calculate_power_spectrum(samples)
        threshold = np.max(power_db) - 3  # -3dB точка
        bandwidth_indices = np.where(power_db > threshold)[0]
        bandwidth = (bandwidth_indices[-1] - bandwidth_indices[0]) * (freqs[1] - freqs[0]) if len(bandwidth_indices) > 1 else 0

        return {
            'energy': energy,
            'peak_power': peak_power,
            'crest_factor': crest_factor,
            'bandwidth_hz': bandwidth,
            'duration_ms': len(samples) / self.sample_rate * 1000,
        }


# ============================================================================
# ОСНОВНОЙ КЛАСС ДЕТЕКТОРА
# ============================================================================

class DroneDetector:
    """Основной класс детектора дронов"""

    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.sdr = None
        self.analyzer = SignalAnalyzer()
        self.running = False
        self.detections: deque = deque(maxlen=1000)
        self.callbacks: List[Callable] = []
        self.detection_lock = threading.Lock()

        # Статистика
        self.stats = {
            'total_scans': 0,
            'total_detections': 0,
            'detections_by_band': {},
            'last_scan_time': None,
        }

        # Частоты для сканирования
        self.scan_frequencies = self.config.get('frequencies', list(DRONE_FREQUENCIES.keys()))

    def initialize_sdr(self) -> bool:
        """Инициализация SDR-приёмника"""
        if not SDR_AVAILABLE:
            logger.warning("SDR not available, running in simulation mode")
            return self._init_simulation_mode()

        try:
            self.sdr = RtlSdr()
            self.sdr.sample_rate = 2.048e6
            self.sdr.gain = self.config.get('gain', 'auto')
            logger.info("RTL-SDR initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize SDR: {e}")
            return self._init_simulation_mode()

    def _init_simulation_mode(self) -> bool:
        """Инициализация режима симуляции для тестирования"""
        logger.info("Running in simulation mode - generating test data")
        self.simulation_mode = True
        return True

    def add_callback(self, callback: Callable):
        """Добавить callback для уведомлений о детектировании"""
        self.callbacks.append(callback)

    def _notify_callbacks(self, detection: DroneDetection):
        """Уведомить все callback'и о детектировании"""
        for callback in self.callbacks:
            try:
                callback(detection)
            except Exception as e:
                logger.error(f"Callback error: {e}")

    def scan_frequency(self, band: FrequencyBand) -> Optional[DroneDetection]:
        """Сканирование одного диапазона частот"""
        try:
            if hasattr(self, 'simulation_mode') and self.simulation_mode:
                return self._simulate_detection(band)

            # Настройка SDR на частоту
            self.sdr.center_freq = band.center_freq
            self.sdr.sample_rate = band.bandwidth

            # Захват samples
            samples = self.sdr.read_samples(256 * 1024)

            # Анализ спектра
            freqs, power_db = self.analyzer.calculate_power_spectrum(samples)
            peaks = self.analyzer.detect_peaks(power_db, band.threshold)

            if len(peaks) > 0:
                # Детектирован сигнал
                max_peak_idx = peaks[np.argmax(power_db[peaks])]
                signal_strength = power_db[max_peak_idx]

                # Определение точной частоты
                exact_freq = band.center_freq + freqs[max_peak_idx] - band.bandwidth / 2

                # Анализ паттерна
                pattern_info = self.analyzer.analyze_signal_pattern(samples)

                # Определение типа дрона
                drone_type = self._identify_drone_type(band, pattern_info)

                # Расчёт уверенности
                confidence = min(1.0, (signal_strength - self.analyzer.noise_floor) / band.threshold / 2)

                detection = DroneDetection(
                    timestamp=datetime.now().isoformat(),
                    frequency_band=band.name,
                    frequency_mhz=exact_freq / 1e6,
                    signal_strength_db=signal_strength,
                    confidence=confidence,
                    drone_type=drone_type,
                    duration_ms=pattern_info['duration_ms'],
                    raw_data=pattern_info
                )

                return detection

        except Exception as e:
            logger.error(f"Error scanning {band.name}: {e}")

        return None

    def _simulate_detection(self, band: FrequencyBand) -> Optional[DroneDetection]:
        """Симуляция детектирования для тестирования"""
        # Случайное детектирование с вероятностью 10%
        if np.random.random() < 0.1:
            return DroneDetection(
                timestamp=datetime.now().isoformat(),
                frequency_band=band.name,
                frequency_mhz=band.center_freq / 1e6 + np.random.uniform(-1, 1),
                signal_strength_db=np.random.uniform(-40, -20),
                confidence=np.random.uniform(0.5, 0.95),
                drone_type=np.random.choice(band.drone_types),
                duration_ms=np.random.uniform(10, 500),
            )
        return None

    def _identify_drone_type(self, band: FrequencyBand, pattern_info: Dict) -> str:
        """Идентификация типа дрона по сигнатуре"""
        # Упрощённая идентификация по полосе частот
        if band.drone_types:
            return band.drone_types[0]
        return "Unknown"

    def scan_cycle(self):
        """Один цикл сканирования всех частот"""
        self.stats['total_scans'] += 1
        self.stats['last_scan_time'] = datetime.now().isoformat()

        for band_key in self.scan_frequencies:
            if band_key not in DRONE_FREQUENCIES:
                continue

            band = DRONE_FREQUENCIES[band_key]
            detection = self.scan_frequency(band)

            if detection:
                with self.detection_lock:
                    self.detections.append(detection)
                    self.stats['total_detections'] += 1
                    self.stats['detections_by_band'][band.name] = \
                        self.stats['detections_by_band'].get(band.name, 0) + 1

                logger.info(f"Detected signal on {band.name}: {detection.drone_type}")
                self._notify_callbacks(detection)

    def start(self):
        """Запуск детектора"""
        if not self.initialize_sdr():
            logger.error("Failed to initialize detector")
            return False

        self.running = True
        scan_interval = self.config.get('scan_interval', 0.5)  # секунд между сканированиями

        logger.info("Starting drone detection...")
        logger.info(f"Monitoring frequencies: {self.scan_frequencies}")

        while self.running:
            self.scan_cycle()
            time.sleep(scan_interval)

        return True

    def stop(self):
        """Остановка детектора"""
        self.running = False
        if self.sdr:
            self.sdr.close()
        logger.info("Drone detector stopped")

    def get_recent_detections(self, count: int = 50) -> List[Dict]:
        """Получить последние детектирования"""
        with self.detection_lock:
            return [d.to_dict() for d in list(self.detections)[-count:]]

    def get_stats(self) -> Dict:
        """Получить статистику"""
        return self.stats.copy()

    def export_detections(self, filename: str):
        """Экспорт детектирований в JSON"""
        with self.detection_lock:
            data = {
                'export_time': datetime.now().isoformat(),
                'detections': [d.to_dict() for d in self.detections],
                'statistics': self.stats
            }
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        logger.info(f"Exported {len(self.detections)} detections to {filename}")


# ============================================================================
# API ДЛЯ ВНЕШНЕГО ИНТЕРФЕЙСА
# ============================================================================

class DetectorAPI:
    """API для взаимодействия с веб-интерфейсом"""

    def __init__(self, detector: DroneDetector):
        self.detector = detector
        self.subscribers = []

    def get_status(self) -> Dict:
        """Получить статус детектора"""
        return {
            'running': self.detector.running,
            'statistics': self.detector.get_stats(),
            'recent_detections': self.detector.get_recent_detections(10),
            'monitored_bands': list(self.detector.scan_frequencies),
        }

    def get_detections(self, since: Optional[str] = None, band: Optional[str] = None) -> List[Dict]:
        """Получить детектирования с фильтрацией"""
        detections = self.detector.get_recent_detections(100)

        if since:
            detections = [d for d in detections if d['timestamp'] > since]

        if band:
            detections = [d for d in detections if band in d['frequency_band']]

        return detections

    def set_frequency_bands(self, bands: List[str]):
        """Установить диапазоны для мониторинга"""
        valid_bands = [b for b in bands if b in DRONE_FREQUENCIES]
        self.detector.scan_frequencies = valid_bands
        return {'monitored_bands': valid_bands}


# ============================================================================
# ТОЧКА ВХОДА
# ============================================================================

def main():
    """Главная функция"""
    print("=" * 60)
    print("  DRONE DETECTOR - Raspberry Pi + RTL-SDR")
    print("=" * 60)

    # Конфигурация
    config = {
        'frequencies': ['433_control', '868_control', '24_data'],  # Основные частоты
        'gain': 'auto',
        'scan_interval': 0.5,
    }

    # Создание детектора
    detector = DroneDetector(config)

    # Добавление callback для вывода детектирований
    def on_detection(detection: DroneDetection):
        print(f"\n[ALERT] {detection.timestamp}")
        print(f"  Band: {detection.frequency_band}")
        print(f"  Freq: {detection.frequency_mhz:.3f} MHz")
        print(f"  Signal: {detection.signal_strength_db:.1f} dB")
        print(f"  Drone: {detection.drone_type}")
        print(f"  Confidence: {detection.confidence:.0%}\n")

    detector.add_callback(on_detection)

    # Обработка сигнала для корректного завершения
    def signal_handler(sig, frame):
        print("\nStopping detector...")
        detector.stop()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)

    # Запуск
    try:
        detector.start()
    except KeyboardInterrupt:
        detector.stop()


if __name__ == "__main__":
    main()
