"""
EXTENSION GUIDE - Adding New Games & Features
Как расширить бот новыми играми и функциями
"""

# ============== ДОБАВЛЕНИЕ НОВОЙ ИГРЫ ==============

# 1. Добавить класс игры в services/games.py

class CrashGame:
    """
    Crash Game - Множитель растёт, нужно вовремя кешировать
    """
    BASE_MULTIPLIER = 1.0
    CRASH_CHANCE = 0.02  # 2% шанс краша на каждый шаг
    
    @staticmethod
    def play(bet_amount: int, actions: list) -> GameResult:
        """
        args:
            actions: list of "hold" или "cashout"
        """
        multiplier = CrashGame.BASE_MULTIPLIER
        crashed = False
        
        for action in actions:
            if action == "cashout":
                win = int(bet_amount * multiplier)
                return GameResult(
                    is_win=True,
                    win_amount=win,
                    message=f"✅ Кешировано на x{multiplier:.2f}\n💰 ${win/100:.2f}",
                    data=json.dumps({"game": "crash", "multiplier": multiplier})
                )
            
            # Проверить краш
            if random.random() < CrashGame.CRASH_CHANCE:
                crashed = True
                break
            
            multiplier += 0.1
        
        if crashed:
            return GameResult(
                is_win=False,
                win_amount=0,
                message=f"💣 Краш на x{multiplier:.2f}!",
                data=json.dumps({"game": "crash", "crashed_at": multiplier})
            )


# 2. Добавить обработчик в handlers/games_menu.py

@router.callback_query(F.data == "game_crash")
async def select_crash(callback: CallbackQuery):
    """Select CRASH game"""
    text = """
🚀 <b>CRASH GAME</b>

Множитель растёт, но может внезапно упасть!
Кешируйте вовремя или потеряете всё.

1.00x -> 1.10x -> 1.20x -> 💣 CRASH!

Выигрыш: x1.5+ до x100

Выберите ставку:
    """

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="$1", callback_data="crash_bet_100")],
        [InlineKeyboardButton(text="$5", callback_data="crash_bet_500")],
        [InlineKeyboardButton(text="$10", callback_data="crash_bet_1000")],
    ])

    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode="HTML")


# 3. Добавить в handlers/games_play.py

@router.callback_query(F.data.startswith("crash_bet_"))
async def crash_play(callback: CallbackQuery, state: FSMContext):
    user_id = callback.from_user.id
    user = await db.get_user(user_id)
    
    bet_str = callback.data.replace("crash_bet_", "")
    bet_amount = int(bet_str)
    
    # ... same balance checks ...
    
    # Симуляция игры
    result = CrashGame.play(bet_amount, ["hold", "hold", "cashout"])  # пример
    # В реальной версии пользователь выбирает действия в реальном времени
    
    # Log and update balance
    # ...


# ============== ДОБАВЛЕНИЕ АДМИН КОМАНДЫ ==============

# В handlers/admin.py добавить:

@router.message(Command("set_game_multiplier"))
async def set_game_multiplier(message: Message):
    """Change game multipliers (Owner only)"""
    if message.from_user.id != Config.OWNER_ID:
        await message.answer("❌ Только Owner")
        return
    
    args = message.text.split()
    if len(args) < 3:
        await message.answer("/set_game_multiplier [game] [multiplier]\nПример: /set_game_multiplier dice 2.5")
        return
    
    game_name = args[1].upper()
    multiplier = float(args[2])
    
    # Обновить в config или database
    # Это изменит выплаты для этой игры
    
    await message.answer(f"✅ {game_name} множитель изменён на {multiplier}x")


# ============== ДОБАВЛЕНИЕ НОВОЙ ФУНКЦИИ ==============

# Например, ТУРНИРЫ между игроками

# 1. Добавить таблицу в database.py init_db():

CREATE TABLE IF NOT EXISTS tournaments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    buy_in INTEGER NOT NULL,
    prize_pool INTEGER DEFAULT 0,
    status TEXT DEFAULT 'active',  -- active, finished
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    finished_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS tournament_players (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tournament_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    score INTEGER DEFAULT 0,
    position INTEGER,
    prize_won INTEGER,
    FOREIGN KEY (tournament_id) REFERENCES tournaments(id),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

# 2. Добавить методы в Database класс:

async def create_tournament(self, name: str, buy_in: int) -> int:
    async with self.get_connection() as conn:
        cursor = await conn.execute(
            "INSERT INTO tournaments (name, buy_in) VALUES (?, ?)",
            (name, buy_in)
        )
        return cursor.lastrowid

async def join_tournament(self, tournament_id: int, user_id: int, buy_in: int) -> bool:
    # Deduct buy-in from player
    if not await self.update_balance(user_id, -buy_in):
        return False
    
    async with self.get_connection() as conn:
        await conn.execute(
            "INSERT INTO tournament_players (tournament_id, user_id) VALUES (?, ?)",
            (tournament_id, user_id)
        )
        # Add to prize pool
        await conn.execute(
            "UPDATE tournaments SET prize_pool = prize_pool + ? WHERE id = ?",
            (buy_in, tournament_id)
        )
    return True

# 3. Добавить handler в handlers/tournaments.py

@router.message(Command("tournaments"))
async def show_tournaments(message: Message):
    user_id = message.from_user.id
    
    # Показать активные турниры
    tournaments = await db.get_active_tournaments()
    
    text = "🏆 <b>АКТИВНЫЕ ТУРНИРЫ</b>\n\n"
    for t in tournaments:
        text += f"• {t['name']} - Entry: ${t['buy_in']/100:.2f}, Prize: ${t['prize_pool']/100:.2f}\n"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"Присоединиться", callback_data=f"join_tournament_{t['id']}")] 
        for t in tournaments
    ])
    
    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")


# ============== ИНТЕГРАЦИЯ CRYPTOBOT ==============

# 1. Установить aiocryptopay
pip install aiocryptopay

# 2. Добавить в config.py

CRYPTOPAY_API_KEY = os.getenv("CRYPTOPAY_API_KEY")

# 3. Создать сервис в services/crypto.py

from aiocryptopay import AioCryptoPay

async def create_invoice(amount: int, currency: str = "USDT") -> str:
    """Create CryptoBot invoice"""
    crypto = AioCryptoPay(token=Config.CRYPTOPAY_API_KEY)
    
    invoice = await crypto.create_invoice(
        asset=currency,
        amount=amount / 100,  # Convert from cents
        description=f"Casino Deposit",
    )
    
    return invoice.pay_url

# 4. Добавить handler для депозита

@router.message(Command("deposit"))
async def deposit_handler(message: Message):
    user_id = message.from_user.id
    
    # Предложить суммы
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="$10", callback_data="deposit_1000")],
        [InlineKeyboardButton(text="$50", callback_data="deposit_5000")],
        [InlineKeyboardButton(text="$100", callback_data="deposit_10000")],
    ])
    
    await message.answer("💳 Выберите сумму депозита:", reply_markup=keyboard)

@router.callback_query(F.data.startswith("deposit_"))
async def process_deposit(callback: CallbackQuery):
    amount_str = callback.data.replace("deposit_", "")
    amount = int(amount_str)
    
    # Создать invoice
    invoice_url = await create_invoice(amount)
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 Оплатить", url=invoice_url)],
    ])
    
    await callback.message.edit_text(
        f"💳 Ссылка на оплату (${amount/100:.2f}):\n{invoice_url}",
        reply_markup=keyboard
    )


# ============== DAILY BONUS ==============

# 1. Добавить колонку в users

ALTER TABLE users ADD COLUMN last_bonus_date DATE;

# 2. Добавить handler

@router.message(Command("daily_bonus"))
async def daily_bonus(message: Message):
    user_id = message.from_user.id
    user = await db.get_user(user_id)
    
    today = datetime.now().date()
    
    if user.get("last_bonus_date") == str(today):
        await message.answer("❌ Бонус уже получен сегодня. Вернитесь завтра!")
        return
    
    bonus = 5000  # $50
    await db.update_balance(user_id, bonus)
    await db.add_admin_action(
        user_id, "daily_bonus_claimed", amount=bonus
    )
    
    await message.answer(f"🎁 Вы получили дневной бонус: ${bonus/100:.2f}!")


# ============== REFERRAL SYSTEM ==============

# 1. Добавить в handlers/start.py

@router.message(Command("ref"))
async def referral_link(message: Message):
    user = await db.get_user(message.from_user.id)
    ref_code = user["referral_code"]
    
    ref_link = f"https://t.me/your_bot?start=ref_{ref_code}"
    
    text = f"""
👥 <b>РЕФЕРАЛЬНАЯ СИСТЕМА</b>

Ваша ссылка:
<code>{ref_link}</code>

Получайте 10% от каждого депозита реферала!
    """
    
    await message.answer(text, parse_mode="HTML")

# 2. Обработать параметр start

@router.message(CommandStart())
async def start_with_ref(message: Message, state: FSMContext):
    args = message.text.split()
    if len(args) > 1 and args[1].startswith("ref_"):
        ref_code = args[1].replace("ref_", "")
        # Найти реферера
        referrer = await db.get_user_by_ref_code(ref_code)
        if referrer:
            await db.add_referral(referrer["user_id"], message.from_user.id)


# ============== PROGRESSIVE JACKPOT ==============

# Каждая ставка добавляет процент в jackpot

CREATE TABLE IF NOT EXISTS jackpot (
    id INTEGER PRIMARY KEY,
    amount INTEGER DEFAULT 0,
    last_winner_id INTEGER,
    last_winner_time TIMESTAMP
);

# При каждой ставке:
jackpot_contribution = bet_amount * 0.01  # 1%
await db.increase_jackpot(jackpot_contribution)

# Jackpot выигрывается редко (0.1% шанс)
if random.random() < 0.001:
    jackpot = await db.get_jackpot()
    await db.update_balance(user_id, jackpot["amount"])
    await db.reset_jackpot()
    # Уведомить всех игроков


# ============== АВТОМАТИЧЕСКОЕ ТЕСТИРОВАНИЕ ==============

# tests/test_games.py

import pytest
from services import DiceGame, SlotsGame

def test_dice_game():
    result = DiceGame.play(1000, "low")
    assert result.is_win in [True, False]
    assert result.win_amount in [0, 2000]

def test_slots_game():
    result = SlotsGame.play(1000)
    assert result.is_win in [True, False]

@pytest.mark.asyncio
async def test_create_user():
    user = await db.get_or_create_user(123, "testuser")
    assert user["balance"] == Config.STARTING_BALANCE


# ============== WEBHOOK ВМЕСТО POLLING ==============

# Для production рекомендуется вебхук вместо polling

from aiogram.types import Update
from aiohttp import web

async def handle_webhook(request):
    update_data = await request.json()
    update = Update(**update_data)
    await dp.feed_update(bot, update)
    return web.Response()

app = web.Application()
app.router.post('/webhook', handle_webhook)

# Запустить:
web.run_app(app, host='localhost', port=8080)
