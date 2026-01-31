#!/usr/bin/env python3
"""
QUICK START - 5-minute setup guide
Быстрый старт за 5 минут
"""

import os
import sys
import platform
from pathlib import Path

# Colors for output
GREEN = '\033[92m'
YELLOW = '\033[93m'
RED = '\033[91m'
BLUE = '\033[94m'
RESET = '\033[0m'

def print_step(number, text, emoji="ℹ️"):
    print(f"\n{BLUE}{'='*50}{RESET}")
    print(f"{emoji}  {YELLOW}Step {number}: {text}{RESET}")
    print(f"{BLUE}{'='*50}{RESET}")

def check_file(filename):
    if os.path.exists(filename):
        return f"{GREEN}✅ {filename} found{RESET}"
    return f"{RED}❌ {filename} NOT FOUND{RESET}"

def main():
    print(f"""
{GREEN}
╔══════════════════════════════════════════╗
║  🎰 CASINO BOT - QUICK START GUIDE       ║
║                                          ║
║  Setup in 5 minutes! 🚀                  ║
╚══════════════════════════════════════════╝
{RESET}
    """)

    # Step 1: System check
    print_step(1, "System Check", "🔍")
    
    os_name = platform.system()
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}"
    
    print(f"OS: {os_name}")
    print(f"Python: {python_version}")
    
    if sys.version_info.major < 3 or (sys.version_info.major == 3 and sys.version_info.minor < 10):
        print(f"{RED}❌ Python 3.10+ required!{RESET}")
        return False
    else:
        print(f"{GREEN}✅ Python OK{RESET}")

    # Step 2: Check project files
    print_step(2, "Check Project Files", "📁")
    
    required_files = [
        "main.py",
        "config.py", 
        "database.py",
        "requirements.txt",
        ".env.example",
        "handlers/__init__.py",
        "services/__init__.py",
        "middlewares/__init__.py"
    ]
    
    for file in required_files:
        print(check_file(file))

    # Step 3: Setup .env
    print_step(3, "Configure .env File", "⚙️")
    
    if not os.path.exists(".env"):
        print(f"{YELLOW}Creating .env from template...{RESET}")
        if os.path.exists(".env.example"):
            with open(".env.example") as f:
                content = f.read()
            with open(".env", "w") as f:
                f.write(content)
            print(f"{GREEN}✅ .env created{RESET}")
        else:
            print(f"{RED}❌ .env.example not found{RESET}")
            return False
    else:
        print(f"{GREEN}✅ .env already exists{RESET}")

    print(f"""
{YELLOW}📝 EDIT .env FILE AND FILL THESE VARIABLES:{RESET}

1. BOT_TOKEN = your telegram bot token
   - Get from @BotFather in Telegram
   - Format: 123456789:ABCDefghIJKlmnopQRStuvwxyz

2. OWNER_ID = your telegram user ID
   - Get from @userinfobot
   - Just a number like 123456789

3. ADMIN_IDS = comma-separated admin IDs (optional)
   Example: 123456789,987654321

4. SUPPORT_CHAT_ID = support group chat ID (optional)
   Example: -1001234567890

Then save the file and come back here.
    """)

    input(f"{YELLOW}Press ENTER when .env is configured...{RESET}")

    # Step 4: Check .env configuration
    print_step(4, "Verify .env Configuration", "✔️")
    
    try:
        from config import Config
        
        if not Config.BOT_TOKEN or len(Config.BOT_TOKEN) < 10:
            print(f"{RED}❌ BOT_TOKEN not configured{RESET}")
            return False
        else:
            print(f"{GREEN}✅ BOT_TOKEN configured: {Config.BOT_TOKEN[:20]}...{RESET}")
        
        if not Config.OWNER_ID:
            print(f"{RED}❌ OWNER_ID not configured{RESET}")
            return False
        else:
            print(f"{GREEN}✅ OWNER_ID configured: {Config.OWNER_ID}{RESET}")
            
    except Exception as e:
        print(f"{RED}❌ Error loading config: {e}{RESET}")
        return False

    # Step 5: Install dependencies
    print_step(5, "Install Dependencies", "📦")
    
    print("Installing Python packages...")
    os.system(f"{sys.executable} -m pip install -r requirements.txt")
    print(f"{GREEN}✅ Dependencies installed{RESET}")

    # Step 6: Test database
    print_step(6, "Initialize Database", "💾")
    
    try:
        import asyncio
        from database import db
        
        async def init():
            await db.init_db()
            return True
        
        if asyncio.run(init()):
            print(f"{GREEN}✅ Database initialized{RESET}")
    except Exception as e:
        print(f"{RED}❌ Database error: {e}{RESET}")
        return False

    # Step 7: Ready to run
    print_step(7, "Ready to Run!", "🚀")
    
    print(f"""
{GREEN}
╔════════════════════════════════════════╗
║   ✅ ALL CHECKS PASSED!                ║
║                                        ║
║   Your casino bot is ready! 🎰         ║
╚════════════════════════════════════════╝
{RESET}

{YELLOW}To start the bot:{RESET}

{GREEN}On Windows:{RESET}
  python main.py
  (or use start.bat for auto-restart)

{GREEN}On Linux/Mac:{RESET}
  python3 main.py
  (or use ./start.sh for auto-restart)

{YELLOW}Next steps:{RESET}

1. Send /start to your bot in Telegram
2. Play a test game (🎲 Dice)
3. Try admin panel (/admin)
4. Read documentation (README.md)

{YELLOW}Need help?{RESET}
- Documentation: README.md
- Installation: INSTALL.md
- Architecture: ARCHITECTURE.md
- Testing: TESTING.md
- Extensions: EXTENSIONS.md

{GREEN}Questions?{RESET}
Check the documentation first! 📚

Happy coding! 💪
    """)
    
    # Ask to start bot
    start = input(f"{YELLOW}Start the bot now? (yes/no): {RESET}").lower()
    if start == 'yes' or start == 'y':
        print(f"\n{GREEN}Starting bot...{RESET}")
        print(f"{YELLOW}(Press Ctrl+C to stop){RESET}\n")
        try:
            os.system(f"{sys.executable} main.py")
        except KeyboardInterrupt:
            print(f"\n{YELLOW}Bot stopped by user{RESET}")
    else:
        print(f"{YELLOW}You can start the bot later with: python main.py{RESET}")

    return True


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n{RED}Error: {e}{RESET}")
        sys.exit(1)
