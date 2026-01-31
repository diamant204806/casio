"""
CASINO BOT - COMPLETE ARCHITECTURE DOCUMENTATION
полная документация архитектуры казино-бота
"""

# ============== СТРУКТУРА ПРОЕКТА ==============

casino_bot/
│
├── 📄 main.py                          # Entry point - Главная точка входа
├── 📄 config.py                        # Configuration & Constants
├── 📄 database.py                      # SQLite + async operations
├── 📄 requirements.txt                 # Python dependencies
│
├── 📋 .env.example                     # Environment template
├── 📋 .env                             # (не коммитится!) Secret tokens
│
├── 🔧 start.sh                         # Linux/Mac auto-restart script
├── 🔧 start.bat                        # Windows auto-restart script
├── 🔧 casino-bot.service               # Systemd service file
│
├── 📚 README.md                        # Main documentation
├── 📚 INSTALL.md                       # Installation guide
├── 📚 EXTENSIONS.md                    # Adding new games
├── 📚 TESTING.md                       # Testing guide
│
├── 📦 handlers/                        # Telegram command/callback handlers
│   ├── __init__.py                    # Router exports
│   ├── start.py                       # /start, /menu commands
│   ├── games_menu.py                  # Game selection menu
│   ├── games_play.py                  # Game execution logic
│   └── admin.py                       # Admin panel & commands
│
├── 🛡️ middlewares/                     # Aiogram middlewares
│   └── __init__.py
│       └── LicenseMiddleware          # Kill-switch for licenses
│       └── RateLimitMiddleware        # Anti-spam
│       └── BanCheckMiddleware         # Ban verification
│
├── 🎮 services/                        # Game logic & business logic
│   ├── __init__.py                    # Service exports
│   └── games.py
│       ├── DiceGame                   # Dice (x2)
│       ├── SlotsGame                  # Slots (x20 jackpot)
│       ├── MinesGame                  # Mines (variable)
│       ├── RouletteGame               # Roulette (x2-x36)
│       └── BlackjackGame              # Blackjack (x2)
│
├── 📊 backups/                         # Database backups (auto-created)
│
└── 🗄️ casino.db                        # SQLite database (auto-created)


# ============== DATA FLOW ==============

User sends command
    ↓
Telegram API → Bot receives update
    ↓
LicenseMiddleware checks expiry_date
    ├─ If expired & not Owner → Block
    └─ If valid → Continue
    ↓
RateLimitMiddleware checks spam
    ├─ If spam → Ignore
    └─ If ok → Continue
    ↓
BanCheckMiddleware checks ban status
    ├─ If banned → Block
    └─ If ok → Continue
    ↓
Handler processes command/callback
    ├─ handlers/start.py (for /start, /menu)
    ├─ handlers/games_menu.py (for game selection)
    ├─ handlers/games_play.py (for game execution)
    └─ handlers/admin.py (for admin commands)
    ↓
Service executes game logic (if needed)
    └─ services/games.py (DiceGame.play(), etc.)
    ↓
Database persists results
    └─ database.py (add_game_result(), update_balance(), etc.)
    ↓
Response sent back to user via Telegram


# ============== DATABASE SCHEMA ==============

TABLE: users
├── user_id (INT, PRIMARY KEY)          # Telegram user ID
├── username (TEXT)                    # Telegram @username
├── first_name (TEXT)                  # User's first name
├── role (TEXT)                        # owner/admin/moderator/user
├── balance (INT)                      # In cents (10000 = $100)
├── total_bets (INT)                   # Lifetime bets count
├── total_wins (INT)                   # Total winning games
├── total_losses (INT)                 # Total losing games
├── games_played (INT)                 # Total games played
├── referrer_id (INT)                  # Who referred this user
├── referral_code (TEXT, UNIQUE)       # This user's ref code
├── banned (INT)                       # 0 or 1
├── muted (INT)                        # 0 or 1
├── created_at (TIMESTAMP)             # Registration time
└── updated_at (TIMESTAMP)             # Last update

TABLE: game_history
├── id (INT, PRIMARY KEY AUTOINCREMENT)
├── user_id (INT, FK)                  # Who played
├── game_name (TEXT)                   # DICE, SLOTS, MINES, etc.
├── bet_amount (INT)                   # How much bet (in cents)
├── win_amount (INT)                   # Payout (0 if lost)
├── is_win (INT)                       # 0 or 1
├── result_data (TEXT)                 # JSON with game details
└── created_at (TIMESTAMP)             # Game time

TABLE: fsm_states
├── user_id (INT, PRIMARY KEY, FK)     # User
├── state (TEXT)                       # FSM state name
├── data (TEXT)                        # FSM data (JSON)
└── updated_at (TIMESTAMP)             # Last update

TABLE: admin_actions
├── id (INT, PRIMARY KEY AUTOINCREMENT)
├── admin_id (INT, FK)                 # Who did action
├── action (TEXT)                      # ban, promote, add_balance, etc.
├── target_user_id (INT, FK)           # Who was affected
├── amount (INT)                       # Amount (if relevant)
├── reason (TEXT)                      # Why
└── created_at (TIMESTAMP)             # When

TABLE: withdrawals
├── id (INT, PRIMARY KEY AUTOINCREMENT)
├── user_id (INT, FK)                  # Who wants to withdraw
├── amount (INT)                       # How much (in cents)
├── status (TEXT)                      # pending/approved/rejected
├── wallet_address (TEXT)              # Crypto wallet
├── created_at (TIMESTAMP)             # Request time
└── processed_at (TIMESTAMP)           # When approved/rejected

TABLE: fake_wins
├── id (INT, PRIMARY KEY AUTOINCREMENT)
├── user_id (INT, FK or NULL)          # If real win
├── username (TEXT)                    # Display name
├── amount (INT)                       # Win amount (in cents)
├── game_name (TEXT)                   # Which game
└── created_at (TIMESTAMP)             # When

TABLE: admin_actions (used for logging)
├── Similar to above
└── Used for audit trail


# ============== ROLE HIERARCHY ==============

Owner (Level 4) - Ultimate control
├─ Access all admin commands
├─ Can promote/demote users
├─ Can ban/unban anyone
├─ Can renew license (/renew_license)
├─ Can fake wins
└─ Only one who can use bot if license expired

Admin (Level 3) - Manage users & balance
├─ Can /add_balance, /set_balance
├─ Can /promote to moderator or user
├─ Can /ban, /unban
├─ Can fake wins
└─ Cannot renew license

Moderator (Level 2) - Basic moderation
├─ Can /ban, /unban, /mute, /unmute
├─ Can view statistics
└─ Cannot modify balance

User (Level 1) - Play only
├─ Can play games
├─ Can withdraw funds
├─ Can use referral link
└─ Cannot moderate anyone


# ============== KEY FEATURES ==============

🔐 License System (Kill-Switch)
├─ Every request checked by LicenseMiddleware
├─ If date > LICENSE_EXPIRY_DATE:
│  ├─ Only Owner gets access
│  └─ Others see "License expired" message
└─ Owner can /renew_license [secret] [days] to extend

💾 Persistence
├─ SQLite with WAL mode (Write-Ahead Logging)
├─ Data survives bot restart
├─ FSM states saved to DB
└─ Automatic periodic backups

🎮 5+ Games
├─ 🎲 Dice: x2 multiplier
├─ 🎰 Slots: x20 jackpot
├─ 💎 Mines: variable x1.5-x10
├─ 🎡 Roulette: x2 or x36
└─ 🃏 Blackjack: x2

👥 Referral System
├─ Each user has unique ref code
├─ Track who invited who
├─ Get referral link: /ref
└─ Earn commission from referrals (customizable)

🤖 Social Engineering (Fake Wins)
├─ Admin can /fake_win [amount] [username] [game]
├─ Shows fake win to all players
├─ Makes bot look active
└─ Encourages new players to join

💬 Group Support
├─ Works in private chats
├─ Works in supergroups
├─ Anti-spam built-in
└─ Messages auto-delete (optional)

📊 Admin Panel
├─ /admin - Main panel
├─ Balance management
├─ User management
├─ Ban/mute system
├─ Statistics view
└─ License renewal


# ============== GAME MECHANICS ==============

🎲 DICE
├─ User predicts LOW (1-3) or HIGH (4-6)
├─ Bot rolls dice (1-6)
├─ Correct prediction wins
├─ Payout: x2
└─ Example: Bet $10 → Win $20

🎰 SLOTS
├─ 3 reels with 5 symbols each
├─ Match symbols for win
├─ Combinations:
│  ├─ 7 7 7 = x20 (Jackpot!)
│  ├─ Two matches = x3
│  └─ No match = Lose
└─ Example: Bet $10 → Win $200 (jackpot)

💎 MINES
├─ 3x3 grid with 3 mines
├─ Click cells to reveal treasure
├─ Each safe click increases multiplier
├─ Hit mine = Lose
├─ Cash out anytime to keep winnings
└─ Multiplier: x1.5 → x2.0 → x2.5 → x3.0...

🎡 ROULETTE
├─ 37 numbers (0-36)
├─ Bet on RED, BLACK, or ZERO
├─ Red & Black: x2 payout
├─ Zero: x36 payout
└─ Example: Bet $10 on RED → Win $20

🃏 BLACKJACK
├─ Get cards value close to 21
├─ Win if 17-21
├─ Lose if bust or < 17
├─ Payout: x2
└─ Example: Bet $10 → Win $20


# ============== DEPLOYMENT STEPS ==============

1️⃣ PREPARE SERVER
   - Ubuntu 20.04+ or Python 3.10+
   - Git installed
   - 512MB RAM minimum
   - 100MB disk for DB

2️⃣ CLONE & SETUP
   git clone https://github.com/your-repo/casino_bot.git
   cd casino_bot
   cp .env.example .env

3️⃣ CONFIGURE .env
   BOT_TOKEN=123456789:ABCDefghIJKlmnopQRStuvwxyz
   OWNER_ID=123456789
   LICENSE_EXPIRY_DATE=2027-12-31
   LICENSE_SECRET_KEY=your_secret_key

4️⃣ TEST LOCALLY
   python3 main.py
   # Send /start in Telegram
   # Play a game to verify

5️⃣ SETUP SYSTEMD (Linux)
   sudo cp casino-bot.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable casino-bot
   sudo systemctl start casino-bot

6️⃣ MONITOR
   sudo systemctl status casino-bot
   sudo journalctl -fu casino-bot
   tail -f casino_bot.log

7️⃣ BACKUP DATABASE
   cp casino.db casino.db.backup_$(date +%Y%m%d)
   # Setup cron for automatic backups

8️⃣ SCALE OPTIONAL
   - Set up multiple instances with same DB
   - Use load balancer if needed
   - Monitor concurrent users


# ============== SECURITY CHECKLIST ==============

☑️ Never commit .env file
☑️ Use strong LICENSE_SECRET_KEY
☑️ Rotate DB backups to secure location
☑️ Validate all user inputs
☑️ Rate limit API calls
☑️ Log all admin actions
☑️ Monitor for suspicious activity
☑️ Keep Python & dependencies updated
☑️ Use HTTPS for webhooks (if applicable)
☑️ Restrict admin access by IP (optional)
☑️ Enable 2FA for Owner account (Telegram)
☑️ Regular security audits
☑️ Monitor memory usage (prevent OOM)
☑️ Keep bot token secret
☑️ Test disaster recovery regularly


# ============== MONETIZATION OPTIONS ==============

💰 Revenue Models:

1. Withdrawal Commission
   - 2-5% fee on withdrawals
   - Automatic deduction from amount

2. VIP Subscription
   - $5/month for extra benefits
   - Higher daily bonus
   - Special cosmetics
   - Ad-free experience

3. House Edge
   - Built-in 2-3% advantage
   - On every bet
   - Over time, guarantees profit

4. Affiliate Program
   - Sell bot source code to others
   - $100-500 per license
   - Support & updates included

5. Advertising
   - Show ads in game menus
   - Partner casino promotions
   - Sponsored games

6. Premium Features
   - Unlock new games for $2.99
   - Cosmetics (themes, avatars)
   - Custom bet limits


# ============== PERFORMANCE OPTIMIZATION ==============

🚀 Already optimized in this version:
├─ Async I/O with aiosqlite
├─ WAL mode for fast commits
├─ Indexes on frequent queries
├─ Connection pooling ready
├─ Middleware early filtering
├─ Rate limiting built-in
└─ Memory-efficient FSM

📈 Further optimizations (optional):
├─ Redis caching for stats
├─ Connection pooling
├─ Sharding by user_id
├─ CDN for static files
└─ Webhook instead of polling


# ============== SUPPORT & MAINTENANCE ==============

📞 Regular Maintenance Tasks:

Daily:
- Monitor bot status
- Check error logs
- Review new users

Weekly:
- Check database size
- Review withdrawal requests
- Check license expiry

Monthly:
- Backup data to external storage
- Update Python packages
- Review analytics

Quarterly:
- Security audit
- Performance review
- User feedback implementation

Annually:
- Major version update
- Infrastructure review
- Growth planning


# ============== TROUBLESHOOTING ==============

❌ Bot not responding
→ Check systemd status: sudo systemctl status casino-bot
→ Check logs: tail -f casino_bot.log
→ Verify BOT_TOKEN in .env

❌ "Database is locked"
→ Kill python: pkill -9 python3
→ Check WAL files: ls -la casino.db*
→ Restart bot

❌ Memory usage increasing
→ Check for memory leaks: ps aux | grep python
→ Restart bot regularly
→ Monitor with: watch -n 1 'ps aux | grep python'

❌ License expired message
→ Check LICENSE_EXPIRY_DATE in config.py
→ Owner can use /renew_license SECRET 30
→ Verify date format: YYYY-MM-DD

❌ Players can't withdraw
→ Check CRYPTOBOT_API_KEY
→ Verify wallet addresses format
→ Check balance > withdrawal amount

❌ Games crashing
→ Check game logic in services/games.py
→ Verify bet amount within MIN_BET and MAX_BET
→ Test with /test_game command


print("""
╔════════════════════════════════════════════╗
║    🎰 CASINO BOT - READY FOR DEPLOYMENT  ║
║                                            ║
║   ✅ Full SaaS architecture                ║
║   ✅ Production-ready code                 ║
║   ✅ Persistent database                   ║
║   ✅ License kill-switch                   ║
║   ✅ 5+ games                              ║
║   ✅ Admin panel                           ║
║   ✅ Auto-restart scripts                  ║
║   ✅ Complete documentation                ║
║                                            ║
║   📖 Read: README.md                      ║
║   🚀 Deploy: INSTALL.md                   ║
║   🧪 Test: TESTING.md                     ║
║   🎮 Extend: EXTENSIONS.md                ║
║                                            ║
║   Questions? Check the docs first! 📚    ║
╚════════════════════════════════════════════╝
""")
