# Drone Detector - Raspberry Pi + RTL-SDR

## Структура проекта

```
drone-detector/
├── docs/
│   └── drone_detector_guide.pdf    # Полная техническая документация
├── src/
│   ├── drone_detector.py           # Основной модуль детектирования
│   └── web_server.py               # Web-сервер с REST API
├── config.json                     # Конфигурация системы
├── install.sh                      # Скрипт автоматической установки
└── README.md                       # Этот файл
```

## Быстрый старт

### 1. Требования к оборудованию

| Компонент | Рекомендуемая модель | Цена |
|-----------|---------------------|------|
| Raspberry Pi | Pi 4 Model B (4GB) | ~$55 |
| SDR приёмник | RTL-SDR v3 или HackRF One | $25-300 |
| Антенна | Телескопическая / Discone | $10-50 |
| Блок питания | 5V 3A USB-C | ~$10 |
| SD-карта | 32GB Class 10 | ~$10 |

### 2. Установка

```bash
# Копируйте файлы на Raspberry Pi
scp -r drone-detector pi@raspberry-pi:/home/pi/

# Подключитесь по SSH
ssh pi@raspberry-pi

# Запустите установку
cd /home/pi/drone-detector
chmod +x install.sh
sudo ./install.sh
```

### 3. Доступ к веб-интерфейсу

После установки откройте в браузере:
```
http://<IP-адрес-Raspberry-Pi>/
```

API доступен по адресу:
```
http://<IP-адрес-Raspberry-Pi>/api/status
```

## Мониторимые частоты

| Диапазон | Частота | Назначение | Типы дронов |
|----------|---------|------------|-------------|
| 433 MHz | 433.92 MHz | Пульты управления | Hubsan, Syma, Generic RC |
| 868 MHz | 868.0 MHz | EU пульты | DJI (EU), Parrot |
| 915 MHz | 915.0 MHz | US пульты | DJI (US), Autel |
| 2.4 GHz | 2440 MHz | WiFi-подобные сигналы | DJI Mavic, Phantom, Mini |
| 5.8 GHz | 5800 MHz | FPV видео | FPV Racing, DJI FPV |

## API Endpoints

| Метод | Endpoint | Описание |
|-------|----------|----------|
| GET | /api/status | Статус системы |
| GET | /api/detections | Список детектирований |
| GET | /api/frequencies | Доступные частоты |
| POST | /api/start | Запуск детектора |
| POST | /api/stop | Остановка детектора |
| POST | /api/export | Экспорт данных |

## Полезные команды

```bash
# Проверка SDR
rtl_test -t

# Ручное сканирование спектра
rtl_power -f 433M:434M:1k -e 10s spectrum.csv

# Просмотр логов
tail -f /var/log/drone-detector/detector.log

# Управление службами
sudo supervisorctl status
sudo supervisorctl restart drone-detector
```

## Ограничения

1. **Дальность детектирования**: 1-3 км в зависимости от условий
2. **Военные дроны**: Используют шифрование, детектировать сложнее
3. **Правовые аспекты**: Проверьте местное законодательство

## Лицензия

MIT License
