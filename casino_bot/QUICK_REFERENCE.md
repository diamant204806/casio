# 🎰 CASINO BOT - QUICK REFERENCE
# Быстрая справка по всем командам

## 🚀 ЗАПУСК

```bash
# Windows
start.bat

# Linux/Mac
./start.sh

# Прямой Python
python3 main.py

# С проверкой
python3 verify.py
```

## 👤 ПОЛЬЗОВАТЕЛЬСКИЕ КОМАНДЫ

```
/start              - Начать играть
/menu               - Главное меню
/ref                - Получить реферальную ссылку
/balance            - Проверить баланс
/deposit            - Пополнить баланс
/withdraw           - Вывести деньги
/help               - Справка
```

## 🔐 АДМИН КОМАНДЫ (Owner/Admin)

```
/admin                          - Админ панель

# Управление балансом
/add_balance [user_id] [amount]     - Добавить деньги
/set_balance [user_id] [amount]     - Установить баланс

# Управление ролями  
/promote [user_id] [role]           - Повысить роль
                                      (admin/moderator/user)

# Модерация
/ban [user_id] [reason]             - Забанить пользователя
/unban [user_id]                    - Разбанить пользователя
/mute [user_id]                     - Замьютить
/unmute [user_id]                   - Размьютить

# Маркетинг
/fake_win [amount] [username] [game] - Опубликовать выигрыш

# Лицензия (Owner only)
/renew_license [secret] [days]      - Продлить лицензию
```

## 🎮 ИГРЫ

| Игра | Команда | Выигрыш | Описание |
|------|---------|---------|---------|
| 🎲 DICE | /game_dice | x2 | Угадай LOW или HIGH |
| 🎰 SLOTS | /game_slots | x20 | 3 барабана, 7️⃣7️⃣7️⃣ = Jackpot |
| 💎 MINES | /game_mines | x1.5-x10 | Открывай ячейки, избегай бомб |
| 🎡 ROULETTE | /game_roulette | x2-x36 | Red/Black/Zero |
| 🃏 BLACKJACK | /game_blackjack | x2 | Классический блэкджек |

## 📊 СТАТИСТИКА

```
/stats              - Ваша статистика
/leaderboard        - Топ 10 игроков
/online             - Сколько игроков онлайн
```

## ⚙️ КОНФИГУРАЦИЯ

### .env переменные

```env
# Telegram
BOT_TOKEN=123456789:ABCDefghIJKlmnopQRStuvwxyz
OWNER_ID=123456789
ADMIN_IDS=123456789,987654321
SUPPORT_CHAT_ID=-1001234567890

# Лицензия (SaaS)
LICENSE_EXPIRY_DATE=2026-12-31
LICENSE_SECRET_KEY=super_secret_key_12345

# Крипто (опционально)
CRYPTOBOT_API_KEY=YOUR_API_KEY

# БД
DB_PATH=./casino.db
BACKUP_INTERVAL=3600

# Игры
MIN_BET=10
MAX_BET=100000
STARTING_BALANCE=10000

# Каналы
BOT_CHANNEL=https://t.me/your_channel
SUPPORT_CHANNEL=https://t.me/your_support

# Отладка
DEBUG=False
LOG_LEVEL=INFO
```

## 📁 ФАЙЛЫ

```
casino_bot/
├── main.py                  - Entry point ⭐
├── config.py                - Конфигурация
├── database.py              - БД операции
├── requirements.txt         - Зависимости
├── .env.example             - Шаблон .env
│
├── handlers/
│   ├── start.py            - /start команда
│   ├── games_menu.py       - Выбор игр
│   ├── games_play.py       - Игровая логика
│   └── admin.py            - /admin панель
│
├── middlewares/
│   └── __init__.py         - Фильтры
│
├── services/
│   └── games.py            - Логика игр
│
├── start.sh                - Linux запуск
├── start.bat               - Windows запуск
├── verify.py               - Проверка установки
├── quickstart.py           - Мастер установки
│
└── 📚 Документация
    ├── README.md           - Основное
    ├── INSTALL.md          - Установка
    ├── ARCHITECTURE.md     - Архитектура
    ├── EXTENSIONS.md       - Расширения
    ├── TESTING.md          - Тестирование
    └── PROJECT_SUMMARY.md  - Резюме
```

## 💾 БД СТРУКТУРА

### Таблицы

- **users** - Пользователи, балансы, роли
- **game_history** - История всех игр
- **fsm_states** - Состояния FSM
- **admin_actions** - Логирование админ-действий
- **withdrawals** - Запросы вывода денег
- **fake_wins** - Фейк выигрыши

### SQL примеры

```sql
-- Проверить баланс пользователя
SELECT balance FROM users WHERE user_id = 123456789;

-- Топ 10 игроков
SELECT username, total_wins, balance 
FROM users 
ORDER BY total_wins DESC 
LIMIT 10;

-- История игр конкретного пользователя
SELECT * FROM game_history 
WHERE user_id = 123456789 
ORDER BY created_at DESC;

-- Статистика
SELECT COUNT(*) as total_games, 
       SUM(CASE WHEN is_win=1 THEN 1 ELSE 0 END) as total_wins,
       SUM(win_amount) as total_payouts
FROM game_history;
```

## 🔧 ХОТФИКСЫ (Common Issues)

### Проблема: БОТ не отвечает
```bash
# 1. Проверить логи
tail -f casino_bot.log

# 2. Проверить .env
cat .env | grep BOT_TOKEN

# 3. Перезагрузить
systemctl restart casino-bot
```

### Проблема: "Database is locked"
```bash
# Убить процесс
pkill -9 python3

# Проверить WAL файлы
ls -la casino.db*

# Перезагрузить
python3 main.py
```

### Проблема: License expired
```bash
# Only Owner can renew
/renew_license super_secret_key_12345 30
```

### Проблема: Памяти растёт
```bash
# Мониторить
watch -n 1 'ps aux | grep python'

# Перезагрузить бота
systemctl restart casino-bot
```

## 📊 МОНИТОРИНГ

```bash
# Статус
systemctl status casino-bot

# Логи real-time
journalctl -fu casino-bot

# Последние ошибки
grep ERROR casino_bot.log | tail -20

# База данных размер
du -h casino.db

# Активные игроки (SQL)
sqlite3 casino.db "SELECT COUNT(*) FROM users;"

# Top памяти
ps aux --sort=-%mem | head -5
```

## 🚀 РАЗВЁРТЫВАНИЕ

### На VPS (Ubuntu)

```bash
# 1. Clone
git clone <repo> /opt/casino_bot
cd /opt/casino_bot

# 2. Setup
cp .env.example .env
nano .env  # Edit

# 3. Service
sudo cp casino-bot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable casino-bot
sudo systemctl start casino-bot

# 4. Monitor
sudo systemctl status casino-bot
```

### На Termux (Android)

```bash
apt install python3 git
git clone <repo>
cd casino_bot
pip install -r requirements.txt
python3 main.py
```

## 💰 МОНЕТИЗАЦИЯ

### House Edge
Добавить в services/games.py:
```python
# 2% комиссия
house_cut = bet_amount * 0.02
player_winnings = result.win_amount - house_cut
```

### VIP Subscription
```python
# /subscribe 4.99 за месяц
if user.get("is_vip"):
    bonus = 5000  # Дневной бонус
```

### Withdrawal Commission
```python
# 5% на выводе
commission = withdrawal_amount * 0.05
actual_payout = withdrawal_amount - commission
```

## 🧪 ТЕСТИРОВАНИЕ

```bash
# Быстрая проверка
python3 verify.py

# Unit tests
pytest tests/

# Load test (100 пользователей)
python3 -c "import asyncio; from tests.load_test import load_test_concurrent_games; asyncio.run(load_test_concurrent_games(100, 10))"

# Manual Telegram test
1. Send /start
2. Play a game
3. Check /admin
4. Try /balance
```

## 📞 ПОМОЩЬ

- **README.md** - Start here! Основное описание
- **INSTALL.md** - Как установить
- **ARCHITECTURE.md** - Техническое описание
- **EXTENSIONS.md** - Как расширять
- **TESTING.md** - Примеры тестов
- **FILES_CREATED.md** - Полный список файлов

## 🎯 QUICK START (5 MINUTES)

```bash
# 1. Setup
cp .env.example .env
nano .env  # Заполнить BOT_TOKEN и OWNER_ID

# 2. Install
pip install -r requirements.txt

# 3. Run
python3 main.py

# 4. Test
# Send /start in Telegram to your bot

# 5. Play
# Select a game and play!
```

---

**Версия:** 1.0.0  
**Состояние:** Production-Ready ✅  
**Поддержка:** Встроена в документацию  
**Лицензия:** Proprietary (SaaS)  

🎰 **Удачи!** 🎰
