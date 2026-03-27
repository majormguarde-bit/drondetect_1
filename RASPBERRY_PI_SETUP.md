# Настройка Raspberry Pi + RTL-SDR для Drone Detector

## Оборудование

### Список компонентов

| Компонент | Рекомендуемая модель | Альтернатива | Цена |
|-----------|---------------------|--------------|------|
| Одноплатный компьютер | Raspberry Pi 4 Model B (4GB RAM) | RPi 3B+ (2GB) | ~$55 |
| SDR-приёмник | RTL-SDR Blog V3 | HackRF One, NooElec NESDR | $25–300 |
| Антенна широкополосная | Discone (25–1300 MHz) | Телескопическая | $15–50 |
| Антенна 2.4/5.8 GHz | Двухдиапазонная WiFi-антенна | Патч-антенна | $10–20 |
| Блок питания | 5V 3A USB-C (официальный RPi) | Любой 5V 3A | ~$10 |
| MicroSD карта | 32GB Class 10 / A1 | 64GB | ~$10 |
| Корпус | Официальный RPi корпус | Любой совместимый | ~$10 |
| USB-хаб (опционально) | USB 3.0 хаб с питанием | — | ~$15 |
| Кабель USB | USB-A → Micro-USB (для RTL-SDR) | — | ~$5 |

---

## Схема соединения оборудования

```
                    ┌─────────────────────────────────────────────┐
                    │           RASPBERRY PI 4 MODEL B            │
                    │                                             │
                    │  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
                    │  │  USB 3.0 │  │  USB 3.0 │  │  USB 2.0 │  │
                    │  └────┬─────┘  └────┬─────┘  └────┬─────┘  │
                    │       │             │              │         │
                    │  ┌────┴─────┐       │         ┌───┴──────┐  │
                    │  │ RTL-SDR  │       │         │ Клавиат. │  │
                    │  │  Blog V3 │       │         │  / Мышь  │  │
                    │  └────┬─────┘       │         └──────────┘  │
                    │       │             │                        │
                    │  ┌────┴──────────┐  │  ┌──────────────────┐ │
                    │  │  USB-хаб с   │◄─┘  │   Ethernet RJ45  │ │
                    │  │   питанием   │     │  (к роутеру/ПК)  │ │
                    │  └──────────────┘     └──────────────────┘ │
                    │                                             │
                    │  ┌──────────────────────────────────────┐  │
                    │  │         GPIO (40 пинов)              │  │
                    │  │  [не используется в базовой схеме]   │  │
                    │  └──────────────────────────────────────┘  │
                    │                                             │
                    │  ┌──────────┐  ┌──────────────────────┐   │
                    │  │ MicroSD  │  │  USB-C Power (5V 3A) │   │
                    │  │  32GB+   │  │    Блок питания       │   │
                    │  └──────────┘  └──────────────────────┘   │
                    └─────────────────────────────────────────────┘
                                          │
                                          │ Ethernet
                                          ▼
                    ┌─────────────────────────────────────────────┐
                    │              РОУТЕР / СВИТЧ                 │
                    │                                             │
                    │         IP: 192.168.1.x (DHCP)             │
                    └─────────────────────────────────────────────┘
                                          │
                                          │ WiFi / Ethernet
                                          ▼
                    ┌─────────────────────────────────────────────┐
                    │         КОМПЬЮТЕР ОПЕРАТОРА                 │
                    │                                             │
                    │   Браузер → http://192.168.1.xxx:3000       │
                    │   SSH     → ssh pi@192.168.1.xxx            │
                    └─────────────────────────────────────────────┘


                         АНТЕННЫ (подключаются к RTL-SDR)
                         ─────────────────────────────────

    ┌──────────────────────────────────────────────────────────────┐
    │                                                              │
    │   RTL-SDR Blog V3                                            │
    │   ┌─────────────┐                                           │
    │   │  SMA разъём │◄──── Кабель SMA ────► Discone антенна     │
    │   │  (50 Ом)    │                       (25–1300 MHz)       │
    │   └─────────────┘                       Покрывает:          │
    │                                         • 433 MHz (пульты)  │
    │                                         • 868 MHz (EU)      │
    │                                         • 915 MHz (US)      │
    │                                         • 1.5 GHz (GPS)     │
    └──────────────────────────────────────────────────────────────┘

    Для 2.4 GHz и 5.8 GHz (DJI, FPV):
    ┌──────────────────────────────────────────────────────────────┐
    │   Второй SDR (опционально) или переключатель антенн         │
    │   ┌─────────────┐                                           │
    │   │  SMA разъём │◄──── Кабель SMA ────► WiFi антенна        │
    │   │             │                       2.4 / 5.8 GHz       │
    │   └─────────────┘                                           │
    └──────────────────────────────────────────────────────────────┘


                    РАЗМЕЩЕНИЕ АНТЕННЫ (вид сверху)
                    ─────────────────────────────────

                              Антенна
                                 │
                                 │ (вертикально, на высоте 2–5м)
                                 │
                    ┌────────────┴────────────┐
                    │                         │
                    │    Зона покрытия        │
                    │    ≈ 1–3 км радиус      │
                    │                         │
                    │         [Pi]            │
                    │                         │
                    └─────────────────────────┘
```

---

## Шаг 1 — Подготовка SD-карты

### Установка Raspberry Pi OS

1. Скачайте [Raspberry Pi Imager](https://www.raspberrypi.com/software/)
2. Вставьте MicroSD карту в компьютер
3. В Imager выберите:
   - **OS**: Raspberry Pi OS Lite (64-bit) — без GUI, экономит ресурсы
   - **Storage**: ваша SD-карта
4. Нажмите иконку шестерёнки (настройки) и задайте:
   - Hostname: `dronedetector`
   - Username: `pi`, Password: ваш пароль
   - WiFi SSID и пароль (если нужен WiFi)
   - Включите SSH
5. Запишите образ

---

## Шаг 2 — Первый запуск и подключение

### Подключение по SSH

```bash
# Найти IP адрес Raspberry Pi в сети
nmap -sn 192.168.1.0/24 | grep -i raspberry

# Подключиться
ssh pi@192.168.1.xxx
# или по hostname
ssh pi@dronedetector.local
```

### Первоначальная настройка системы

```bash
# Обновить систему
sudo apt update && sudo apt upgrade -y

# Настроить локаль, часовой пояс
sudo raspi-config
# → Localisation Options → Timezone → выбрать свой регион
# → Localisation Options → Locale → en_US.UTF-8

# Расширить файловую систему на всю SD-карту
sudo raspi-config
# → Advanced Options → Expand Filesystem

sudo reboot
```

---

## Шаг 3 — Установка RTL-SDR драйверов

```bash
# Установить зависимости для сборки
sudo apt install -y git cmake build-essential libusb-1.0-0-dev

# Клонировать и собрать rtl-sdr
cd /opt
sudo git clone https://github.com/osmocom/rtl-sdr.git
cd rtl-sdr
sudo mkdir build && cd build
sudo cmake ../ -DINSTALL_UDEV_RULES=ON -DDETACH_KERNEL_DRIVER=ON
sudo make -j4
sudo make install
sudo ldconfig

# Установить правила udev (доступ без sudo)
sudo cp /opt/rtl-sdr/rtl-sdr.rules /etc/udev/rules.d/99-rtl-sdr.rules
sudo udevadm control --reload-rules
sudo udevadm trigger

# Добавить пользователя в группу plugdev
sudo usermod -aG plugdev pi
```

### Проверка RTL-SDR

Подключите RTL-SDR в USB-порт и выполните:

```bash
# Тест устройства
rtl_test -t

# Ожидаемый вывод:
# Found 1 device(s):
#   0:  Realtek, RTL2838UHIDIR, SN: 00000001
# Using device 0: Generic RTL2832U OEM
# Found Rafael Micro R820T tuner
# Supported gain values (29): 0.0 1.0 2.0 ...
# Sampling at 2048000 S/s.
# No E4000 tuner found, aborting.

# Сканирование спектра 433 MHz (тест антенны)
rtl_power -f 433M:434M:1k -e 10s /tmp/scan.csv
cat /tmp/scan.csv
```

---

## Шаг 4 — Установка Node.js и Bun

```bash
# Node.js через nvm
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash
source ~/.bashrc
nvm install 20
nvm use 20
node --version

# Bun
curl -fsSL https://bun.sh/install | bash
source ~/.bashrc
bun --version
```

---

## Шаг 5 — Установка Python-детектора

```bash
# Зависимости Python
sudo apt install -y python3-dev python3-pip python3-venv

# Создать виртуальное окружение
python3 -m venv /opt/drone-detector/venv
source /opt/drone-detector/venv/bin/activate

# Установить пакеты
pip install pyrtlsdr numpy scipy flask

# Скопировать файлы детектора
sudo mkdir -p /opt/drone-detector/app
sudo cp /home/pi/drondetect_1/download/drone-detector/src/*.py /opt/drone-detector/app/
sudo cp /home/pi/drondetect_1/download/drone-detector/config.json /opt/drone-detector/app/
```

---

## Шаг 6 — Установка веб-приложения (Next.js)

```bash
# Клонировать репозиторий
cd /home/pi
git clone https://github.com/majormguarde-bit/drondetect_1.git
cd drondetect_1

# Настроить .env
echo "DATABASE_URL=file:$(pwd)/db/custom.db" > .env

# Создать директорию БД
mkdir -p db

# Установить зависимости
bun install

# Инициализировать базу данных
bun run db:generate
bun run db:push
```

---

## Шаг 7 — Автозапуск через systemd

### Сервис для Next.js приложения

```bash
sudo nano /etc/systemd/system/drondetect-web.service
```

```ini
[Unit]
Description=Drone Detector Web App (Next.js)
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/drondetect_1
ExecStart=/home/pi/.bun/bin/bun run dev
Restart=on-failure
RestartSec=5
StandardOutput=journal
StandardError=journal
Environment=NODE_ENV=development

[Install]
WantedBy=multi-user.target
```

### Сервис для Python-детектора

```bash
sudo nano /etc/systemd/system/drone-detector.service
```

```ini
[Unit]
Description=Drone Detector (RTL-SDR)
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/drone-detector/app
ExecStart=/opt/drone-detector/venv/bin/python drone_detector.py
Restart=on-failure
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

### Активация сервисов

```bash
sudo systemctl daemon-reload

# Включить автозапуск
sudo systemctl enable drondetect-web
sudo systemctl enable drone-detector

# Запустить сейчас
sudo systemctl start drondetect-web
sudo systemctl start drone-detector

# Проверить статус
sudo systemctl status drondetect-web
sudo systemctl status drone-detector
```

---

## Шаг 8 — Проверка работы

```bash
# Проверить что Next.js запущен
curl -s http://localhost:3000 | head -c 100

# Проверить Python-детектор
curl -s http://localhost:8080/api/status

# Посмотреть логи
journalctl -u drondetect-web -f
journalctl -u drone-detector -f

# Проверить RTL-SDR
rtl_test -t
```

Откройте браузер на компьютере в той же сети:
```
http://dronedetector.local:3000
```

---

## Полезные команды

```bash
# Управление сервисами
sudo systemctl restart drondetect-web
sudo systemctl stop drone-detector

# Мониторинг ресурсов
htop
vcgencmd measure_temp        # температура CPU
vcgencmd get_throttled       # проверка throttling (0x0 = норма)

# Ручное сканирование частот
rtl_power -f 433M:434M:1k -e 30s /tmp/433.csv   # 433 MHz
rtl_power -f 868M:869M:1k -e 30s /tmp/868.csv   # 868 MHz
rtl_power -f 2400M:2500M:100k -e 30s /tmp/24.csv # 2.4 GHz

# Просмотр подключённых USB устройств
lsusb | grep -i realtek

# Обновить приложение
cd /home/pi/drondetect_1
git pull
bun install
sudo systemctl restart drondetect-web
```

---

## Возможные проблемы

### RTL-SDR не определяется

```bash
# Проверить что устройство видно
lsusb
# Должна быть строка: Bus 00x Device 00x: ID 0bda:2838 Realtek Semiconductor Corp.

# Перезагрузить правила udev
sudo udevadm control --reload-rules && sudo udevadm trigger

# Проверить права
ls -la /dev/bus/usb/
```

### Конфликт с DVB-T драйвером ядра

```bash
# Заблокировать стандартный DVB-T драйвер
echo 'blacklist dvb_usb_rtl28xxu' | sudo tee /etc/modprobe.d/blacklist-rtl.conf
sudo rmmod dvb_usb_rtl28xxu 2>/dev/null || true
sudo reboot
```

### Перегрев Raspberry Pi

```bash
# Проверить температуру
vcgencmd measure_temp
# Норма: до 70°C под нагрузкой

# Если выше 80°C — установить радиатор или активное охлаждение
```

### Недостаточно памяти

```bash
# Уменьшить GPU память (не нужна без монитора)
sudo raspi-config
# → Performance Options → GPU Memory → 16
```

### Next.js не запускается на RPi 3

На RPi 3 с 1GB RAM может не хватить памяти для сборки. Используйте продакшн-сборку:

```bash
# Собрать на мощном компьютере, скопировать на Pi
npm run build
rsync -avz .next/standalone/ pi@dronedetector.local:/home/pi/drondetect_1/.next/standalone/
```
