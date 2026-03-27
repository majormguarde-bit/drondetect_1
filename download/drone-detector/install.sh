#!/bin/bash
# ============================================================================
# Установка Drone Detector на Raspberry Pi
# ============================================================================
# Запуск: chmod +x install.sh && sudo ./install.sh
# ============================================================================

set -e

echo "=============================================="
echo "  DRONE DETECTOR - Installation Script"
echo "  Raspberry Pi + RTL-SDR"
echo "=============================================="

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

# ============================================================================
# 1. ОБНОВЛЕНИЕ СИСТЕМЫ
# ============================================================================
echo ""
echo ">>> Updating system packages..."
apt-get update -qq
apt-get upgrade -y -qq
print_status "System updated"

# ============================================================================
# 2. УСТАНОВКА ЗАВИСИМОСТЕЙ СИСТЕМЫ
# ============================================================================
echo ""
echo ">>> Installing system dependencies..."

# Базовые инструменты
apt-get install -y -qq \
    git \
    cmake \
    build-essential \
    libusb-1.0-0-dev \
    python3-dev \
    python3-pip \
    python3-venv \
    nginx \
    supervisor

print_status "System dependencies installed"

# ============================================================================
# 3. УСТАНОВКА RTL-SDR
# ============================================================================
echo ""
echo ">>> Installing RTL-SDR drivers..."

# Создаём директорию для исходников
mkdir -p /opt/src
cd /opt/src

# Клонируем и компилируем rtl-sdr
if [ ! -d "/opt/src/rtl-sdr" ]; then
    git clone https://github.com/osmocom/rtl-sdr.git
fi

cd rtl-sdr
mkdir -p build
cd build
cmake ../ -DINSTALL_UDEV_RULES=ON -DDETACH_KERNEL_DRIVER=ON
make -j$(nproc)
make install
ldconfig

# Правила udev для RTL-SDR
cp ../rtl-sdr.rules /etc/udev/rules.d/99-rtl-sdr.rules
udevadm control --reload-rules
udevadm trigger

print_status "RTL-SDR drivers installed"

# ============================================================================
# 4. НАСТРОЙКА PYTHON ОКРУЖЕНИЯ
# ============================================================================
echo ""
echo ">>> Setting up Python environment..."

# Создаём виртуальное окружение
PYTHON_VENV="/opt/drone-detector/venv"
mkdir -p /opt/drone-detector
python3 -m venv $PYTHON_VENV

# Активируем и устанавливаем пакеты
source $PYTHON_VENV/bin/activate

pip install --upgrade pip
pip install --upgrade setuptools wheel

# Устанавливаем Python пакеты для SDR
pip install \
    pyrtlsdr \
    numpy \
    scipy \
    matplotlib \
    flask \
    requests

print_status "Python environment configured"

# ============================================================================
# 5. УСТАНОВКА ПРИЛОЖЕНИЯ
# ============================================================================
echo ""
echo ">>> Installing application..."

# Копируем файлы приложения
APP_DIR="/opt/drone-detector/app"
mkdir -p $APP_DIR

# Если скрипт запущен из директории с исходниками
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -f "$SCRIPT_DIR/drone_detector.py" ]; then
    cp "$SCRIPT_DIR"/*.py $APP_DIR/
    print_status "Application files copied"
else
    print_warning "Source files not found in $SCRIPT_DIR"
    print_warning "Please copy drone_detector.py and web_server.py to $APP_DIR/"
fi

# Создаём директорию для логов
mkdir -p /var/log/drone-detector

# ============================================================================
# 6. НАСТРОЙКА SUPERVISOR (АВТОЗАПУСК)
# ============================================================================
echo ""
echo ">>> Configuring supervisor..."

cat > /etc/supervisor/conf.d/drone-detector.conf << 'EOF'
[program:drone-detector]
command=/opt/drone-detector/venv/bin/python /opt/drone-detector/app/drone_detector.py
directory=/opt/drone-detector/app
user=root
autostart=true
autorestart=true
startsecs=5
stopwaitsecs=10
stdout_logfile=/var/log/drone-detector/detector.log
stdout_logfile_maxbytes=10MB
stdout_logfile_backups=5
stderr_logfile=/var/log/drone-detector/error.log
environment=PYTHONUNBUFFERED=1

[program:drone-detector-web]
command=/opt/drone-detector/venv/bin/python /opt/drone-detector/app/web_server.py --port 8080
directory=/opt/drone-detector/app
user=root
autostart=true
autorestart=true
startsecs=3
stdout_logfile=/var/log/drone-detector/web.log
stderr_logfile=/var/log/drone-detector/web-error.log
environment=PYTHONUNBUFFERED=1
EOF

supervisorctl reread
supervisorctl update

print_status "Supervisor configured"

# ============================================================================
# 7. НАСТРОЙКА NGINX (ОБРАТНЫЙ ПРОКСИ)
# ============================================================================
echo ""
echo ">>> Configuring Nginx..."

cat > /etc/nginx/sites-available/drone-detector << 'EOF'
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    # API endpoints
    location /api/ {
        proxy_pass http://127.0.0.1:8080;
    }
}
EOF

# Активируем сайт
rm -f /etc/nginx/sites-enabled/default
ln -sf /etc/nginx/sites-available/drone-detector /etc/nginx/sites-enabled/

# Тестируем и перезапускаем nginx
nginx -t && systemctl restart nginx

print_status "Nginx configured"

# ============================================================================
# 8. ТЕСТИРОВАНИЕ УСТАНОВКИ
# ============================================================================
echo ""
echo ">>> Testing installation..."

# Проверяем RTL-SDR
if rtl_test -t 2>&1 | grep -q "Supported"; then
    print_status "RTL-SDR device detected and working"
else
    print_warning "RTL-SDR not detected. Connect device and run: rtl_test -t"
fi

# Проверяем Python пакеты
if $PYTHON_VENV/bin/python -c "import numpy; import rtlsdr; print('OK')" 2>/dev/null; then
    print_status "Python packages installed correctly"
else
    print_error "Python packages not installed correctly"
fi

# ============================================================================
# 9. ИНФОРМАЦИЯ О ЗАВЕРШЕНИИ
# ============================================================================
echo ""
echo "=============================================="
echo -e "${GREEN}INSTALLATION COMPLETE!${NC}"
echo "=============================================="
echo ""
echo "Web Dashboard: http://$(hostname -I | awk '{print $1}')/"
echo "API Endpoint:  http://$(hostname -I | awk '{print $1}')/api/status"
echo ""
echo "Useful commands:"
echo "  Start detector:   supervisorctl start drone-detector"
echo "  Stop detector:    supervisorctl stop drone-detector"
echo "  View logs:        tail -f /var/log/drone-detector/detector.log"
echo "  Test SDR:         rtl_test -t"
echo "  Manual scan:      rtl_power -f 433M:434M:1k -e 10s scan.csv"
echo ""
echo "Files location:"
echo "  Application:      /opt/drone-detector/app/"
echo "  Logs:             /var/log/drone-detector/"
echo "  Config:           /etc/supervisor/conf.d/drone-detector.conf"
echo ""
