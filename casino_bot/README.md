# 🎰 Elite Casino Bot - Production Guide

## 📋 Описание

Полнофункциональный SaaS казино-бот для Telegram с:
- ✅ Лицензионной системой (kill-switch для зеркал)
- ✅ RBAC (Role-Based Access Control)
- ✅ Персистентной БД с WAL режимом
- ✅ 5+ играми (Dice, Slots, Mines, Roulette, Blackjack)
- ✅ Админ-панелью и модерацией
- ✅ Реферальной системой
- ✅ Социальной инженерией (fake wins)
- ✅ Поддержкой групп и приватных чатов

## 🚀 Быстрый Старт

### Однокомандная установка (Рекомендуется)
```bash
# Скачать и запустить универсальный скрипт
curl -fsSL https://raw.githubusercontent.com/your-repo/casino_bot/main/setup.sh | bash

# Или скачать вручную:
wget https://raw.githubusercontent.com/your-repo/casino_bot/main/setup.sh
chmod +x setup.sh
./setup.sh
```

**Примечание:** Замените `your-repo` на ваш реальный GitHub репозиторий.

**Что делает скрипт:**
- ✅ Автоматически определяет ОС (Linux, macOS, Windows, Android)
- ✅ Устанавливает Python и зависимости
- ✅ Создает виртуальное окружение
- ✅ Настраивает .env файл
- ✅ Устанавливает 24/7 работу (systemd, launchd, termux-services)
- ✅ Запускает бота

### Ручная установка

**На Linux/Ubuntu:**
```bash
git clone <repo>
cd casino_bot
chmod +x start.sh
./start.sh
```

**На Windows:**
```bash
git clone <repo>
cd casino_bot
start.bat
```

**На Android (Termux):**
```bash
apt update && apt install -y python3 git
git clone <repo>
cd casino_bot
python3 -m pip install -r requirements.txt
python3 main.py
```

### 2️⃣ Конфигурация

**Копируем .env:**
```bash
cp .env.example .env
```

**Заполняем переменные:**
```env
BOT_TOKEN=123456789:ABCDefghIJKlmnopQRStuvwxyz
OWNER_ID=123456789
ADMIN_IDS=123456789,987654321
SUPPORT_CHAT_ID=-1001234567890
LICENSE_EXPIRY_DATE=2026-12-31
LICENSE_SECRET_KEY=super_secret_key_12345
DB_PATH=./casino.db
STARTING_BALANCE=10000
```

### 3️⃣ Первый запуск

```bash
# Linux/Mac
./start.sh

# Windows
start.bat

# Manual Python
python3 main.py
```

## 🔄 24/7 Работа

Бот поддерживает автоматический перезапуск при падении и работу 24/7.

### На сервере (Linux/Ubuntu)
```bash
# Установка в /home/casino/casino_bot
sudo useradd -r -s /bin/false casino
sudo mkdir -p /home/casino
sudo chown casino:casino /home/casino

# Установка как системный сервис
sudo cp casino-bot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable casino-bot
sudo systemctl start casino-bot

# Проверка статуса
sudo systemctl status casino-bot

# Просмотр логов
sudo journalctl -u casino-bot -f
```

### На телефоне (Android/Termux) 24/7
```bash
# Установка Termux:Boot для автозапуска
pkg install termux-services
pkg install cronie

# Создать скрипт автозапуска
mkdir -p ~/.termux/boot
echo "#!/data/data/com.termux/files/usr/bin/sh
cd /path/to/casino_bot
./start.sh" > ~/.termux/boot/start_casino.sh
chmod +x ~/.termux/boot/start_casino.sh

# Или использовать tmux для фоновой работы
pkg install tmux
tmux new -s casino "cd casino_bot && ./start.sh"
# Отсоединиться: Ctrl+B, D
# Присоединиться: tmux attach -t casino
```

### На Windows 24/7
```bat
# Использовать планировщик задач
# Создать задачу с триггером "При запуске" и действием start.bat
# Или использовать NSSM для сервиса
```

## 🎮 Игры

### 1. 🎲 DICE (Кубик)
- Ставка на LOW (1-3) или HIGH (4-6)
- Выигрыш: x2
- Быстрая игра, классический азарт

### 2. 🎰 SLOTS (777)
- 3 барабана с символами
- Jackpot (7️⃣ 7️⃣ 7️⃣): x20
- Две семёрки: x3
- Популярная классика

### 3. 💎 MINES (Минёры)
- 3x3 сетка с сокровищами и бомбами
- Каждый клик увеличивает множитель
- Можно кешировать выигрыш в любой момент
- Высокий риск, высокая награда

### 4. 🎡 ROULETTE (Рулетка)
- Красное/Чёрное/Зеро
- Red/Black: x2
- Zero: x36
- Классическое казино

### 5. 🃏 BLACKJACK
- Классический блэкджек
- Выигрыш: x2
- Простые правила

## 🔐 Лицензионная Система

### Kill-Switch для зеркал

**Как это работает:**
1. В `config.py` установлена `LICENSE_EXPIRY_DATE`
2. Каждый запрос проверяется `LicenseMiddleware`
3. Если лицензия истекла - только Owner может использовать бот
4. Остальные получают сообщение о обслуживании

**Продление лицензии (Owner только):**
```
/renew_license super_secret_key_12345 30
```

Это добавляет 30 дней к лицензии.

### Защита от неправильного использования

1. Разработчик поставляет бот с `LICENSE_EXPIRY_DATE`
2. Клиент (зеркало) запускает бота
3. Если срок истёк:
   - Все пользователи блокируются
   - Owner получает доступ (для продления)
   - Бот работает, но только для Owner

**Результат:** Клиент **обязан** платить за лицензию или его бот становится неработающим.

## 👮 Управление Ролями (RBAC)

### Роли
- **Owner** (Уровень 4): Полный доступ, продление лицензии
- **Admin** (Уровень 3): Управление пользователями, балансом
- **Moderator** (Уровень 2): БАН, МЬЮТ, просмотр статистики
- **User** (Уровень 1): Игрок, может рефить, выводить деньги

### Команды

**Повышение в роли:**
```
/promote 123456789 admin
/promote 987654321 moderator
```

**БАН пользователя:**
```
/ban 123456789 Причина спама
/unban 123456789
```

**МЬЮТ (отключение команд):**
```
/mute 123456789
/unmute 123456789
```

## 💰 Финансовая Система

### Баланс

- Хранится в **INTEGER** (копейках/сентах) для точности
- Избегаем проблем с float
- Пример: 10000 = $100.00

### Управление балансом (Admin+)

```
/add_balance 123456789 5000     # +$50
/set_balance 123456789 100000   # Установить $1000
```

### Ставки

```
MIN_BET = 10 ($0.10)
MAX_BET = 100000 ($1000)
```

Пользователь не может ставить вне этих лимитов.

### Вывод средств

1. Пользователь нажимает "💳 Вывод средств"
2. Баланс резервируется
3. Админ видит запрос в `/admin` → "💳 Запросы выводов"
4. Админ одобряет (✅) или отклоняет (❌)
5. При отклонении деньги возвращаются

## 🤖 Социальная Инженерия (Fake Wins)

### Создание поддельного выигрыша

```
/fake_win 500 @Player1 SLOTS
```

**Результат:**
- Отправляется сообщение: "🎉 @Player1 выиграл $5 в SLOTS!"
- Добавляется в "Недавние выигрыши"
- Привлекает новых игроков

**Назначение:**
- Создаёт иллюзию активности
- Показывает, что люди выигрывают
- Привлекает новых игроков

## 📊 Администрирование

### /admin - Главная панель

Доступ только админам и Owner.

**Возможности:**
- 💰 Управление балансом
- 👤 Управление ролями  
- 🚫 БАН/МЬЮТ
- 🎉 Fake wins
- 💳 Одобрение выводов
- 📊 Статистика
- 🔑 Продление лицензии

### Логирование действий

Все админ-действия логируются в БД:
```sql
SELECT * FROM admin_actions ORDER BY created_at DESC;
```

## 💾 Персистентность и Бэкапы

### Автоматические сохранения

**WAL режим (Write-Ahead Logging):**
- Включен автоматически в `database.py`
- Обеспечивает надёжность при сбоях
- Быстрые транзакции

**Периодические бэкапы:**
```python
BACKUP_INTERVAL = 3600  # Каждый час
```

### Восстановление после краша

1. БД использует PRAGMA journal_mode=WAL
2. При перезагрузке состояние восстанавливается
3. Игры Mines сохраняют состояние в FSM (aiosqlite)

## 🛠️ Техническая Архитектура

```
casino_bot/
├── main.py                 # Entry point
├── config.py              # Конфигурация (roles, texts, settings)
├── database.py            # SQLite async + persistence
├── requirements.txt       # Зависимости
├── start.sh              # Linux auto-restart
├── start.bat             # Windows auto-restart
├── .env.example          # Переменные окружения
│
├── middlewares/
│   └── __init__.py       # LicenseMiddleware, RateLimitMiddleware, BanCheckMiddleware
│
├── handlers/
│   ├── __init__.py       # Роутеры
│   ├── start.py          # /start, /menu
│   ├── games_menu.py     # Выбор игр
│   ├── games_play.py     # Логика игр
│   └── admin.py          # /admin, /promote, /ban и т.д.
│
├── services/
│   ├── __init__.py
│   └── games.py          # DiceGame, SlotsGame, MinesGame и т.д.
│
└── backups/              # Директория для бэкапов (если нужно)
```

### Поток данных

```
User Request
    ↓
LicenseMiddleware (проверка лицензии)
    ↓
RateLimitMiddleware (anti-spam)
    ↓
BanCheckMiddleware (проверка бана)
    ↓
Handler (обработчик команды/игры)
    ↓
Database (запись результата)
    ↓
Response to User
```

## 🔄 FSM (Finite State Machine)

Используется для:
- Выбора ставки в играх
- Выбора хода в Mines
- Сохранения состояния между рестартами

```python
class GameStates(StatesGroup):
    playing_dice = State()
    playing_mines = State()
    # и т.д.
```

## 📱 Поддержка Групп

Бот может работать в:
- **Private** (1-на-1 с пользователем)
- **Supergroup** (большие группы)

**Особенности:**
- В группах сообщения удаляются через 30 сек (чистота чата)
- Anti-spam включен
- Каждый пользователь имеет отдельный аккаунт

## 🐛 Отладка

### Логи

```bash
# Просмотр логов
tail -f casino_bot.log

# По ошибкам
grep ERROR casino_bot.log

# По лицензии
grep LICENSE casino_bot.log
```

### Debug режим

В `.env`:
```
DEBUG=True
LOG_LEVEL=DEBUG
```

### Тестирование БД

```bash
sqlite3 casino.db
.tables
SELECT * FROM users;
SELECT * FROM game_history;
```

## 🚀 Развертывание

### На VPS (Ubuntu)

```bash
# SSH на сервер
ssh root@your_vps_ip

# Установка
apt update && apt install -y python3 python3-pip git
git clone <repo> /opt/casino_bot
cd /opt/casino_bot
python3 -m pip install -r requirements.txt

# Конфигурация
cp .env.example .env
nano .env  # Вставляем BOT_TOKEN, OWNER_ID и т.д.

# Фоновый запуск (systemd)
sudo nano /etc/systemd/system/casino-bot.service
```

**Файл service:**
```ini
[Unit]
Description=Casino Bot
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/casino_bot
ExecStart=/bin/bash /opt/casino_bot/start.sh
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable casino-bot
sudo systemctl start casino-bot
sudo systemctl status casino-bot
```

### На Termux (Android)

```bash
apt install python3 git
cd /storage/emulated/0
git clone <repo>
cd casino_bot
pip install -r requirements.txt
python3 main.py
```

## 💬 API Интеграции

### CryptoBot (для выводов)

В будущем версии:
```python
# Генерация invoice
invoice = await cryptobot.create_invoice(
    amount=1000,  # USDT
    currency_code="USDT"
)
```

## 📝 Лучшие Практики

### 1. Безопасность
- ✅ Используйте `.env` для всех секретов
- ✅ Не коммитьте `.env` в git
- ✅ Регулярно меняйте `LICENSE_SECRET_KEY`
- ✅ Делайте бэкапы БД

### 2. Производительность
- ✅ Используйте `aiosqlite` для async DB
- ✅ WAL режим включен
- ✅ Rate limiting предотвращает spam
- ✅ Индексы на часто используемых полях

### 3. Мониторинг
- ✅ Проверяйте логи регулярно
- ✅ Следите за количеством игроков
- ✅ Анализируйте статистику выигрышей

## ⚙️ Конфигурирование

### Изменение лимитов ставок

```python
# config.py
MIN_BET = 10        # $0.10
MAX_BET = 100000    # $1000
```

### Изменение выплат в игр

```python
# services/games.py
DiceGame.WIN_MULTIPLIER = 2.5  # Было 2x
SlotsGame.WIN_MULTIPLIER_JACKPOT = 25  # Было 20x
```

### Изменение стартового баланса

```python
# config.py
STARTING_BALANCE = 50000  # $500 вместо $100
```

## 🎯 Монетизация

### Возможные модели:

1. **Комиссия на вывод:** 2-5% от суммы
2. **VIP-подписка:** $5/месяц за бонусы
3. **Рекламные фото:** Показывать рекламу в меню
4. **Продажа лицензий:** Каждое зеркало платит $100-500/месяц

## 📞 Поддержка

По вопросам разработки казино-ботов:
- 📧 Email: support@casino-bot.dev
- 🔗 Канал: https://t.me/your_channel
- 💬 Chat: https://t.me/your_support

---

**Версия:** 1.0.0  
**Последнее обновление:** 2026-01-18  
**Разработчик:** Your Company  
**Лицензия:** Proprietary (SaaS)  

🎰 **Удачи в развитии вашего казино!** 🎰
