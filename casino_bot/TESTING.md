"""
TEST GUIDE - Тестирование Casino Bot
Примеры тестов и проверки функциональности
"""

# ============== БЫСТРЫЕ ТЕСТЫ ==============

# 1. Проверить конфиг
python3 -c "
from config import Config, Roles
print('✅ Config loaded')
print(f'   Owner: {Config.OWNER_ID}')
print(f'   License: {Config.LICENSE_EXPIRY_DATE}')
print(f'   Min Bet: ${Config.MIN_BET/100:.2f}')
print(f'   Max Bet: ${Config.MAX_BET/100:.2f}')
"

# 2. Проверить БД
python3 << 'EOF'
import asyncio
from database import db

async def test_db():
    await db.init_db()
    # Создать тестового пользователя
    user = await db.get_or_create_user(999999, "testuser", "Test")
    print(f"✅ User created: {user['username']}")
    print(f"   Balance: ${user['balance']/100:.2f}")
    print(f"   Role: {user['role']}")
    
    # Обновить баланс
    await db.update_balance(999999, 50000)
    user = await db.get_user(999999)
    print(f"✅ Balance updated: ${user['balance']/100:.2f}")

asyncio.run(test_db())
EOF

# 3. Протестировать игры
python3 << 'EOF'
from services import DiceGame, SlotsGame, MinesGame, RouletteGame

# Тест Dice
print("🎲 DICE GAME TEST")
for _ in range(10):
    result = DiceGame.play(1000, "low")
    status = "✅ WIN" if result.is_win else "❌ LOSE"
    print(f"  {status}: ${result.win_amount/100:.2f}")

# Тест Slots
print("\n🎰 SLOTS GAME TEST")
wins = 0
for i in range(100):
    result = SlotsGame.play(100)
    if result.is_win:
        wins += 1
print(f"  Wins: {wins}/100 ({wins}%)")

# Тест Mines
print("\n💎 MINES GAME TEST")
result = MinesGame.play(1000, 3)
print(f"  Result: {result}")

# Тест Roulette
print("\n🎡 ROULETTE GAME TEST")
for color in ["red", "black", "zero"]:
    result = RouletteGame.play(1000, color)
    status = "✅ WIN" if result.is_win else "❌ LOSE"
    print(f"  {color.upper()}: {status}")
EOF

# ============== UNIT TESTS ==============

# tests/test_games.py

import pytest
from services import DiceGame, SlotsGame, MinesGame, RouletteGame

class TestDiceGame:
    def test_dice_low_wins(self):
        """Test that low prediction can win"""
        for _ in range(100):
            result = DiceGame.play(1000, "low")
            if result.is_win:
                assert result.win_amount == 2000
                return
        assert False, "Low should win sometimes"
    
    def test_dice_high_wins(self):
        """Test that high prediction can win"""
        for _ in range(100):
            result = DiceGame.play(1000, "high")
            if result.is_win:
                assert result.win_amount == 2000
                return
        assert False, "High should win sometimes"
    
    def test_dice_multiplier(self):
        """Test x2 multiplier"""
        result = DiceGame.play(1000, "low")
        if result.is_win:
            assert result.win_amount == 1000 * 2

class TestSlotsGame:
    def test_slots_has_result(self):
        """Test slots always returns result"""
        result = SlotsGame.play(1000)
        assert result.is_win in [True, False]
        assert result.win_amount >= 0
    
    def test_slots_jackpot(self):
        """Test jackpot payout"""
        for _ in range(1000):
            result = SlotsGame.play(1000)
            if result.is_win and result.win_amount > 20000:  # Jackpot
                assert result.win_amount == 1000 * 20
                return
        # Jackpot should happen eventually

class TestMinesGame:
    def test_mines_state_generated(self):
        """Test mines generates valid state"""
        state = MinesGame.generate_game_state()
        assert len(state["grid"]) == 9
        assert "current_multiplier" in state
    
    def test_mines_render(self):
        """Test mines grid renders"""
        state = MinesGame.generate_game_state()
        grid = MinesGame.render_grid(state)
        assert "❓" in grid


# ============== INTEGRATION TESTS ==============

# tests/test_database.py

import pytest
import asyncio
from database import db
from config import Config, Roles

@pytest.mark.asyncio
async def test_user_creation():
    """Test user creation"""
    user = await db.get_or_create_user(12345, "testuser", "Test")
    assert user["user_id"] == 12345
    assert user["role"] == Roles.USER
    assert user["balance"] == Config.STARTING_BALANCE

@pytest.mark.asyncio
async def test_balance_update():
    """Test balance updates"""
    user_id = 12345
    await db.get_or_create_user(user_id, "test")
    
    # Add balance
    assert await db.update_balance(user_id, 5000)
    user = await db.get_user(user_id)
    assert user["balance"] == Config.STARTING_BALANCE + 5000
    
    # Remove balance
    assert await db.update_balance(user_id, -3000)
    user = await db.get_user(user_id)
    assert user["balance"] == Config.STARTING_BALANCE + 2000

@pytest.mark.asyncio
async def test_game_logging():
    """Test game result logging"""
    user_id = 12345
    await db.get_or_create_user(user_id, "test")
    
    # Log a game
    await db.add_game_result(
        user_id, "DICE", 1000, 2000, True, "{}"
    )
    
    # Check stats
    stats = await db.get_user_stats(user_id)
    assert stats["games_played"] == 1
    assert stats["total_bets"] == 1

@pytest.mark.asyncio
async def test_referral_system():
    """Test referral tracking"""
    referrer_id = 11111
    user_id = 22222
    
    await db.get_or_create_user(referrer_id, "referrer")
    await db.get_or_create_user(user_id, "user")
    
    # Add referral
    await db.add_referral(referrer_id, user_id)
    
    # Check referrals
    referrals = await db.get_referrals(referrer_id)
    assert len(referrals) >= 1

@pytest.mark.asyncio
async def test_ban_system():
    """Test ban/unban"""
    user_id = 12345
    user = await db.get_or_create_user(user_id, "test")
    
    # Ban
    await db.ban_user(user_id)
    user = await db.get_user(user_id)
    assert user["banned"] == 1
    
    # Unban
    await db.unban_user(user_id)
    user = await db.get_user(user_id)
    assert user["banned"] == 0


# ============== LOAD TESTS ==============

# tests/load_test.py - Тест нагрузки на БД

import asyncio
import time
from database import db

async def load_test_concurrent_games(num_users=100, games_per_user=10):
    """Test concurrent game plays"""
    
    start_time = time.time()
    
    async def play_game(user_id):
        user = await db.get_or_create_user(user_id, f"user{user_id}")
        
        for _ in range(games_per_user):
            from services import DiceGame
            result = DiceGame.play(1000, "low")
            
            await db.update_balance(user_id, -1000)
            if result.is_win:
                await db.update_balance(user_id, result.win_amount)
            
            await db.add_game_result(
                user_id, "DICE", 1000,
                result.win_amount if result.is_win else 0,
                result.is_win, ""
            )
    
    # Run concurrent tasks
    tasks = [play_game(i) for i in range(num_users)]
    await asyncio.gather(*tasks)
    
    elapsed = time.time() - start_time
    total_games = num_users * games_per_user
    
    print(f"✅ Load Test Complete")
    print(f"   Users: {num_users}")
    print(f"   Games/user: {games_per_user}")
    print(f"   Total games: {total_games}")
    print(f"   Time: {elapsed:.2f}s")
    print(f"   Games/sec: {total_games/elapsed:.2f}")

# Запустить:
# python3 -c "import asyncio; from tests.load_test import load_test_concurrent_games; asyncio.run(load_test_concurrent_games(100, 10))"


# ============== CHECKLIST ПЕРЕД DEPLOYMENT ==============

# ☐ Проверить .env:
#   ☐ BOT_TOKEN установлен и рабочий
#   ☐ OWNER_ID установлен
#   ☐ LICENSE_EXPIRY_DATE в будущем
#   ☐ Все переменные заполнены

# ☐ Протестировать БД:
#   ☐ Таблицы созданы
#   ☐ Пользователи создаются
#   ☐ Баланс обновляется
#   ☐ Игры логируются

# ☐ Протестировать игры:
#   ☐ Dice работает
#   ☐ Slots работает
#   ☐ Mines работает
#   ☐ Roulette работает
#   ☐ Blackjack работает

# ☐ Протестировать админ команды:
#   ☐ /admin доступен Owner
#   ☐ /add_balance работает
#   ☐ /promote работает
#   ☐ /ban работает

# ☐ Протестировать на целевой платформе:
#   ☐ Linux (VPS)
#   ☐ Windows (локально)
#   ☐ Android (Termux)
#   ☐ Docker (если используется)

# ☐ Проверить производительность:
#   ☐ Нет утечек памяти
#   ☐ БД быстрая (<100ms запрос)
#   ☐ Бот отвечает быстро (<1s)

# ☐ Проверить безопасность:
#   ☐ .env не коммитится
#   ☐ БД защищена (не в /tmp)
#   ☐ Логи не содержат токенов
#   ☐ Admin команды требуют проверки прав

# ☐ Настроить мониторинг:
#   ☐ Логирование включено
#   ☐ Бэкапы БД настроены
#   ☐ Уведомления об ошибках работают
#   ☐ Uptime мониторится


# ============== MANUAL TESTING ==============

# Пошаговое тестирование в Telegram:

# 1. Start test
#    - Отправить /start
#    - ✅ Должно появиться главное меню
#    - ✅ Баланс отображается правильно

# 2. Game test (Dice)
#    - Нажать "🎮 Играть"
#    - Нажать "🎲 DICE"
#    - Выбрать ставку
#    - Выбрать предсказание
#    - ✅ Должен быть результат
#    - ✅ Баланс должен обновиться

# 3. Admin test (Owner only)
#    - Отправить /admin
#    - ✅ Должна открыться админ панель
#    - Выбрать "💰 Управление балансом"
#    - /add_balance <user_id> 10000
#    - ✅ Баланс пользователя должен увеличиться

# 4. Ban test
#    - /ban <test_user_id>
#    - Попросить пользователя отправить /start
#    - ✅ Должно быть сообщение о блокировке
#    - /unban <test_user_id>
#    - ✅ Пользователь снова может играть

# 5. Crash test
#    - Остановить бот (Ctrl+C)
#    - Запустить снова
#    - ✅ Бот должен перезагрузиться
#    - ✅ Данные должны сохраниться
#    - Отправить /balance
#    - ✅ Баланс должен быть прежним


print("""
🎰 Casino Bot - Test Guide Complete

Запустить тесты:
  - Unit: pytest tests/
  - Load: python3 -c "..."
  - Manual: Telegram app

Документация:
  - README.md - Обзор
  - INSTALL.md - Установка
  - EXTENSIONS.md - Расширения
  - tests/ - Примеры тестов

Готово к deployment! 🚀
""")
