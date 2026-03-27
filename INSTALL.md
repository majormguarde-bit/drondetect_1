# Инструкция по установке и запуску на Linux

## Требования

- **OS**: Ubuntu 20.04+ / Debian 11+ / любой современный дистрибутив Linux
- **Node.js**: 18+
- **Bun**: 1.0+ (рекомендуется как основной пакетный менеджер)
- **Git**: для клонирования репозитория

---

## 1. Установка зависимостей системы

### Node.js (через nvm — рекомендуется)

```bash
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash
source ~/.bashrc
nvm install 20
nvm use 20
node --version  # должно быть v20.x.x
```

### Bun

```bash
curl -fsSL https://bun.sh/install | bash
source ~/.bashrc
bun --version  # должно быть 1.x.x
```

---

## 2. Клонирование репозитория

```bash
git clone https://github.com/majormguarde-bit/drondetect_1.git
cd drondetect_1
```

---

## 3. Настройка переменных окружения

Создайте файл `.env` в корне проекта:

```bash
cp .env.example .env 2>/dev/null || touch .env
```

Откройте `.env` и укажите путь к базе данных:

```env
DATABASE_URL=file:/home/<ваш_пользователь>/drondetect_1/db/custom.db
```

> Замените `<ваш_пользователь>` на ваше имя пользователя Linux (`whoami`).
> Путь должен быть абсолютным.

Быстрый способ — сгенерировать автоматически:

```bash
echo "DATABASE_URL=file:$(pwd)/db/custom.db" > .env
```

---

## 4. Создание директории для базы данных

```bash
mkdir -p db
```

---

## 5. Установка зависимостей

```bash
bun install
```

Если bun недоступен, используйте npm:

```bash
npm install
```

---

## 6. Инициализация базы данных

```bash
bun run db:generate   # генерация Prisma Client
bun run db:push       # применение схемы к базе данных
```

Или через npm:

```bash
npx prisma generate
npx prisma db push
```

---

## 7. Запуск

### Режим разработки

```bash
bun run dev
```

Или через npm (на Windows `tee` не работает, но на Linux всё ок):

```bash
npm run dev
```

Приложение будет доступно по адресу: **http://localhost:3000**

---

### Продакшн-сборка

**Шаг 1 — сборка:**

```bash
bun run build
```

**Шаг 2 — запуск:**

```bash
bun run start
```

> Продакшн-сервер также запускается на порту **3000**.

---

## 8. Запуск через готовый скрипт (dev)

В проекте есть скрипт `.zscripts/dev.sh`, который автоматически:
- устанавливает зависимости
- применяет схему БД
- запускает dev-сервер
- ждёт готовности сервера и делает health check

```bash
chmod +x .zscripts/dev.sh
bash .zscripts/dev.sh
```

---

## 9. Проверка работоспособности

```bash
curl -s http://localhost:3000 | head -c 200
```

Или откройте браузер: **http://localhost:3000**

---

## Структура проекта

```
drondetect_1/
├── src/
│   ├── app/          # Next.js App Router (страницы, API routes)
│   ├── components/   # UI компоненты (shadcn/ui)
│   ├── hooks/        # React хуки
│   └── lib/          # Утилиты, Prisma клиент
├── prisma/
│   └── schema.prisma # Схема базы данных
├── db/
│   └── custom.db     # SQLite база данных (создаётся автоматически)
├── public/           # Статические файлы
├── .env              # Переменные окружения
└── .zscripts/        # Вспомогательные bash-скрипты
```

---

## Возможные проблемы

### `bun: command not found`

```bash
source ~/.bashrc
# или
export PATH="$HOME/.bun/bin:$PATH"
```

### Ошибка прав доступа к базе данных

```bash
chmod 755 db/
chmod 644 db/custom.db 2>/dev/null || true
```

### Порт 3000 уже занят

```bash
# Найти процесс
lsof -i :3000
# Убить процесс
kill -9 <PID>
```

Или запустить на другом порту:

```bash
bun run dev -- -p 3001
```

### Ошибка `EACCES` при установке пакетов

Не используйте `sudo` с npm/bun. Вместо этого настройте nvm (см. шаг 1).

---

## Остановка сервера

Нажмите `Ctrl+C` в терминале, где запущен сервер.

Если запущен в фоне:

```bash
# Найти PID
lsof -i :3000
# Остановить
kill <PID>
```
