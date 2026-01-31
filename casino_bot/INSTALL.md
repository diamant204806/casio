"""
INSTALLATION & SETUP GUIDE
Quick reference for deploying the Casino Bot
"""

# ============== УНИВЕРСАЛЬНАЯ УСТАНОВКА (Рекомендуется) ==============

# Одна команда для любой ОС:
curl -fsSL https://raw.githubusercontent.com/your-repo/casino_bot/main/setup.sh | bash

# Скрипт установит бота в:
# - Linux/macOS: ~/casino_bot
# - Windows: %USERPROFILE%\casino_bot
# - Android: /data/data/com.termux/files/home/casino_bot

# Что делает скрипт:
# ✅ Определяет ОС автоматически
# ✅ Скачивает код бота из GitHub
# ✅ Устанавливает Python и зависимости
# ✅ Создает виртуальное окружение
# ✅ Настраивает .env файл
# ✅ Устанавливает 24/7 автозапуск
# ✅ Запускает бота

# После установки отредактируйте .env и перезапустите


# ============== WINDOWS (Локально) ==============

# 1. Установить Python 3.10+
# Скачать с https://www.python.org/

# 2. Скачать проект
git clone https://github.com/your-repo/casino_bot.git
cd casino_bot

# 3. Создать .env файл (копировать из .env.example)
copy .env.example .env
notepad .env

# 4. Заполнить важные переменные:
BOT_TOKEN=123456789:ABCDefghIJKlmnopQRStuvwxyz
OWNER_ID=123456789
DB_PATH=./casino.db

# 5. Запустить (автоматически создаст venv и установит пакеты)
start.bat

# Бот будет перезагружаться при падении


# ============== LINUX / UBUNTU (VPS) ==============

# 1. SSH на сервер
ssh root@your_server_ip

# 2. Обновить систему
apt update && apt upgrade -y
apt install -y python3 python3-pip git sqlite3

# 3. Клонировать репо
cd /opt
git clone https://github.com/your-repo/casino_bot.git
cd casino_bot

# 4. Создать .env
cp .env.example .env
nano .env
# Вставить BOT_TOKEN и другие параметры

# 5. Тестовый запуск
chmod +x start.sh
./start.sh

# 6. Постоянный запуск (systemd)
sudo cp casino-bot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable casino-bot
sudo systemctl start casino-bot

# Проверка статуса:
sudo systemctl status casino-bot
sudo journalctl -fu casino-bot


# ============== ANDROID (Termux) ==============

# 1. Открыть Termux
# Скачать из Google Play

# 2. Обновить pacman
pkg update
pkg install -y python3 git

# 3. Клонировать репо
cd /storage/emulated/0
git clone https://github.com/your-repo/casino_bot.git
cd casino_bot

# 4. Создать .env
cp .env.example .env
nano .env
# Вставить BOT_TOKEN

# 5. Установить пакеты
pip install -r requirements.txt

# 6. Запустить
python3 main.py

# Для постоянного фона используйте:
nohup python3 main.py > bot.log 2>&1 &


# ============== DOCKER (Опционально) ==============

# 1. Создать Dockerfile:
# FROM python:3.11-slim
# WORKDIR /app
# COPY . .
# RUN pip install -r requirements.txt
# CMD ["python3", "main.py"]

# 2. Собрать образ:
docker build -t casino-bot .

# 3. Запустить контейнер:
docker run -d \
  --name casino-bot \
  -e BOT_TOKEN=YOUR_TOKEN \
  -e OWNER_ID=YOUR_ID \
  -v $(pwd)/casino.db:/app/casino.db \
  casino-bot

# 4. Просмотр логов:
docker logs -f casino-bot


# ============== ПОЛУЧЕНИЕ BOT_TOKEN ==============

# 1. Отправить /start боту @BotFather в Telegram
# 2. Нажать /newbot
# 3. Выбрать имя и username бота
# 4. @BotFather вернёт токен вроде:
# 123456789:ABCDefghIJKlmnopQRStuvwxyz

# 5. Вставить в .env файл


# ============== ПОЛУЧЕНИЕ OWNER_ID ==============

# Способ 1: Через @userinfobot
# 1. Отправить /start боту @userinfobot
# 2. Бот вернёт ваш ID

# Способ 2: Запустить ботом и посмотреть логи
# При /start бот выводит: User ID: 123456789


# ============== ПРОВЕРКА УСТАНОВКИ ==============

# 1. Запустить тест БД:
python3 -c "from database import db; import asyncio; asyncio.run(db.init_db())"
# Вывод: Database initialized successfully

# 2. Проверить импорты:
python3 -c "import aiogram; import aiosqlite; print('✅ Все зависимости установлены')"

# 3. Проверить конфиг:
python3 -c "from config import Config; print(f'Token: {Config.BOT_TOKEN[:20]}...'); print(f'Owner: {Config.OWNER_ID}')"


# ============== РЕШЕНИЕ ПРОБЛЕМ ==============

# Проблема: "BOT_TOKEN not set"
# Решение: Проверить .env файл, убедиться что там есть BOT_TOKEN=...

# Проблема: "Database is locked"
# Решение: Убить процесс python и перезагрузить
# pkill -f main.py

# Проблема: "Module not found: aiogram"
# Решение: pip install -r requirements.txt

# Проблема: "License expired"
# Решение: Продлить лицензию /renew_license SECRET 30

# Проблема: "Permission denied" на Linux
# Решение: chmod +x start.sh


# ============== ОБНОВЛЕНИЕ КОДА ==============

# 1. Остановить бот (если systemd):
sudo systemctl stop casino-bot

# 2. Обновить код:
cd /opt/casino_bot
git pull origin main

# 3. Обновить пакеты:
pip install -r requirements.txt --upgrade

# 4. Запустить:
sudo systemctl start casino-bot


# ============== РЕЗЕРВНАЯ КОПИЯ БД ==============

# Linux:
cp casino.db casino.db.backup_$(date +%Y%m%d_%H%M%S)

# Windows:
copy casino.db casino.db.backup_%DATE:~10,4%%DATE:~4,2%%DATE:~7,2%_%TIME:~0,2%%TIME:~3,2%%TIME:~6,2%

# Автоматическая ротация бэкапов:
find . -name "casino.db.backup_*" -mtime +30 -delete  # Удаляет старше 30 дней


# ============== МОНИТОРИНГ ==============

# Просмотр логов:
tail -f casino_bot.log

# По ошибкам:
grep ERROR casino_bot.log | tail -20

# По конкретному пользователю:
grep "123456789" casino_bot.log

# Статистика подключений:
grep "User" casino_bot.log | wc -l

# SQL запросы к БД:
sqlite3 casino.db ".mode column" ".headers on" "SELECT COUNT(*) as Players FROM users;"
