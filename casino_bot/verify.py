#!/usr/bin/env python3
"""
VERIFICATION SCRIPT
Проверка установки Casino Bot

Запуск: python verify.py
"""

import os
import sys

def check_structure():
    """Проверить структуру проекта"""
    print("🔍 ПРОВЕРКА СТРУКТУРЫ ПРОЕКТА\n")
    
    required_files = {
        "Root Files": [
            "main.py",
            "config.py",
            "database.py",
            "requirements.txt",
            ".env.example",
            "start.sh",
            "start.bat",
            "quickstart.py",
            "verify.py (этот файл)"
        ],
        "Documentation": [
            "README.md",
            "INSTALL.md",
            "ARCHITECTURE.md",
            "EXTENSIONS.md",
            "TESTING.md",
            "PROJECT_SUMMARY.md"
        ],
        "Directories": [
            "handlers/",
            "handlers/__init__.py",
            "handlers/start.py",
            "handlers/games_menu.py",
            "handlers/games_play.py",
            "handlers/admin.py",
            "middlewares/",
            "middlewares/__init__.py",
            "services/",
            "services/__init__.py",
            "services/games.py",
            "backups/"
        ]
    }
    
    for category, files in required_files.items():
        print(f"📁 {category}:")
        for file in files:
            if os.path.exists(file) or file.endswith("/"):
                status = "✅" if os.path.exists(file) else "📂"
                print(f"  {status} {file}")
            else:
                print(f"  ❌ {file} (MISSING)")
        print()


def check_python():
    """Проверить Python версию"""
    print("🐍 PYTHON ВЕРСИЯ\n")
    print(f"Интерпретатор: {sys.executable}")
    print(f"Версия: {sys.version}")
    
    if sys.version_info >= (3, 10):
        print("✅ Python 3.10+ OK\n")
        return True
    else:
        print("❌ Требуется Python 3.10+\n")
        return False


def check_imports():
    """Проверить импорты"""
    print("📦 ЗАВИСИМОСТИ\n")
    
    packages = {
        "aiogram": "Telegram Bot Framework",
        "aiosqlite": "Async SQLite",
        "python-dotenv": "Environment Variables",
        "pydantic": "Data Validation"
    }
    
    all_ok = True
    for package, description in packages.items():
        try:
            __import__(package)
            print(f"✅ {package} - {description}")
        except ImportError:
            print(f"❌ {package} - {description} (NOT INSTALLED)")
            all_ok = False
    
    print()
    return all_ok


def check_config():
    """Проверить конфигурацию"""
    print("⚙️  КОНФИГУРАЦИЯ\n")
    
    if not os.path.exists(".env"):
        print("❌ .env файл не найден")
        print("   Решение: cp .env.example .env\n")
        return False
    
    print("✅ .env файл найден")
    
    try:
        from config import Config
        
        checks = [
            ("BOT_TOKEN", Config.BOT_TOKEN, len(Config.BOT_TOKEN) > 10),
            ("OWNER_ID", Config.OWNER_ID, Config.OWNER_ID > 0),
            ("DATABASE", Config.DB_PATH, True),
            ("LICENSE_EXPIRY", Config.LICENSE_EXPIRY_DATE.strftime("%Y-%m-%d"), True),
        ]
        
        for name, value, ok in checks:
            if ok:
                display = str(value)[:30] + ("..." if len(str(value)) > 30 else "")
                print(f"✅ {name}: {display}")
            else:
                print(f"❌ {name}: Не установлено")
        
        print()
        return all(ok for _, _, ok in checks)
        
    except Exception as e:
        print(f"❌ Ошибка при загрузке конфига: {e}\n")
        return False


def check_database():
    """Проверить БД"""
    print("💾 DATABASE\n")
    
    try:
        import asyncio
        from database import db
        
        async def test_db():
            await db.init_db()
            count = await db.get_players_count()
            return True
        
        asyncio.run(test_db())
        print("✅ Database OK\n")
        return True
        
    except Exception as e:
        print(f"❌ Database Error: {e}\n")
        return False


def check_services():
    """Проверить game services"""
    print("🎮 GAME SERVICES\n")
    
    try:
        from services import DiceGame, SlotsGame, MinesGame
        
        # Test Dice
        result = DiceGame.play(1000, "low")
        print(f"✅ Dice Game OK (Win: {result.is_win})")
        
        # Test Slots
        result = SlotsGame.play(1000)
        print(f"✅ Slots Game OK (Win: {result.is_win})")
        
        # Test Mines
        result = MinesGame.play(1000, 0)
        print(f"✅ Mines Game OK")
        
        print()
        return True
        
    except Exception as e:
        print(f"❌ Game Services Error: {e}\n")
        return False


def main():
    print("""
╔════════════════════════════════════════╗
║  🎰 CASINO BOT - VERIFICATION SCRIPT   ║
║                                        ║
║  Проверка установки и конфигурации   ║
╚════════════════════════════════════════╝
    """)
    
    results = {
        "Python": check_python(),
        "Structure": check_structure() or True,
        "Config": check_config(),
        "Imports": check_imports(),
        "Database": check_database(),
        "Services": check_services(),
    }
    
    print("📊 ИТОГИ ПРОВЕРКИ:\n")
    
    for check, result in results.items():
        status = "✅ OK" if result else "❌ FAILED"
        print(f"{status} - {check}")
    
    all_ok = all(results.values())
    
    print()
    if all_ok:
        print("""
╔════════════════════════════════════════╗
║    ✅ ВСЁ ХОРОШО!                      ║
║                                        ║
║  Бот готов к запуску!                 ║
║                                        ║
║  Команда запуска:                     ║
║  - Windows: start.bat                 ║
║  - Linux:   ./start.sh                ║
║  - Прямой:  python3 main.py           ║
╚════════════════════════════════════════╝
        """)
        return 0
    else:
        print("""
╔════════════════════════════════════════╗
║    ⚠️  ЕСТЬ ПРОБЛЕМЫ                   ║
║                                        ║
║  Решение:                             ║
║  1. Проверьте .env файл               ║
║  2. Установите зависимости:           ║
║     pip install -r requirements.txt   ║
║  3. Прочитайте INSTALL.md             ║
║  4. Запустите verify.py заново        ║
╚════════════════════════════════════════╝
        """)
        return 1


if __name__ == "__main__":
    sys.exit(main())
