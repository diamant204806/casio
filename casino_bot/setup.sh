#!/bin/bash

# ============================================
# 🎰 Elite Casino Bot - Universal Setup Script
# ============================================
# This script automatically detects the environment
# and sets up the bot for 24/7 operation
#
# Download: curl -fsSL https://raw.githubusercontent.com/your-repo/casino_bot/main/setup.sh | bash
# GitHub: https://github.com/your-repo/casino_bot
# ============================================

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Detect OS
detect_os() {
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        if [ -f "/system/bin/sh" ] || [ -d "/data/data/com.termux" ]; then
            echo "termux"
        elif [ -f "/etc/os-release" ]; then
            . /etc/os-release
            echo "$ID"
        else
            echo "linux"
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "macos"
    elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "win32" ]]; then
        echo "windows"
    else
        echo "unknown"
    fi
}

OS=$(detect_os)
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_URL="https://github.com/your-username/casino_bot.git"

echo -e "${BLUE}🎰 Elite Casino Bot - Universal Setup${NC}"
echo "========================================"
echo "Detected OS: $OS"
echo "Project Directory: $PROJECT_DIR"
echo ""

# Check if running from GitHub
if [ ! -f "main.py" ]; then
    echo -e "${YELLOW}📥 Downloading Casino Bot...${NC}"
    case $OS in
        "windows")
            BOT_DIR="$USERPROFILE/casino_bot"
            ;;
        "termux")
            BOT_DIR="$HOME/casino_bot"
            ;;
        *)
            BOT_DIR="$HOME/casino_bot"
            ;;
    esac
    mkdir -p "$BOT_DIR"
    cd "$BOT_DIR"
    
    if command -v git &> /dev/null; then
        git clone "$REPO_URL" .
    else
        echo -e "${RED}❌ Git not found. Please install git or download manually.${NC}"
        exit 1
    fi
else
    BOT_DIR="$PROJECT_DIR"
fi

PROJECT_DIR="$BOT_DIR"

# Install dependencies based on OS
install_dependencies() {
    echo -e "${YELLOW}📦 Installing system dependencies...${NC}"

    case $OS in
        "termux")
            pkg update
            if ! command -v python &> /dev/null; then pkg install -y python; fi
            if ! command -v git &> /dev/null; then pkg install -y git; fi
            pip install --upgrade pip
            ;;
        "ubuntu"|"debian")
            sudo apt update
            if ! command -v python3 &> /dev/null; then sudo apt install -y python3; fi
            if ! command -v pip3 &> /dev/null; then sudo apt install -y python3-pip; fi
            if ! command -v git &> /dev/null; then sudo apt install -y git; fi
            if ! command -v sqlite3 &> /dev/null; then sudo apt install -y sqlite3; fi
            ;;
        "centos"|"rhel"|"fedora")
            sudo yum update -y
            if ! command -v python3 &> /dev/null; then sudo yum install -y python3; fi
            if ! command -v pip3 &> /dev/null; then sudo yum install -y python3-pip; fi
            if ! command -v git &> /dev/null; then sudo yum install -y git; fi
            ;;
        "macos")
            if ! command -v brew &> /dev/null; then
                /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
            fi
            if ! command -v python3 &> /dev/null; then brew install python3; fi
            if ! command -v git &> /dev/null; then brew install git; fi
            ;;
        "windows")
            echo -e "${YELLOW}Please ensure Python 3.10+ and git are installed${NC}"
            echo "Download from: https://www.python.org/ and https://git-scm.com/"
            ;;
        *)
            echo -e "${RED}❌ Unsupported OS: $OS${NC}"
            echo "Please install Python 3.10+, pip, git manually"
            ;;
    esac
}

# Setup Python environment
setup_python() {
    echo -e "${YELLOW}🐍 Setting up Python environment...${NC}"

    if [ "$OS" = "termux" ]; then
        pip install -r requirements.txt
    else
        # Create virtual environment
        python3 -m venv venv
        source venv/bin/activate
        pip install --upgrade pip
        pip install -r requirements.txt
    fi

    # Verify installations
    echo -e "${YELLOW}🔍 Verifying Python packages...${NC}"
    python3 -c "
import sys
print(f'Python version: {sys.version}')

try:
    import aiogram
    print(f'✅ aiogram {aiogram.__version__}')
except ImportError:
    print('❌ aiogram not installed')
    pip install aiogram==3.2.0

try:
    import aiosqlite
    print(f'✅ aiosqlite {aiosqlite.__version__}')
except ImportError:
    print('❌ aiosqlite not installed')
    pip install aiosqlite==0.19.0

try:
    import dotenv
    print(f'✅ python-dotenv {dotenv.__version__}')
except ImportError:
    print('❌ python-dotenv not installed')
    pip install python-dotenv==1.0.0

try:
    import pydantic
    print(f'✅ pydantic {pydantic.__version__}')
except ImportError:
    print('❌ pydantic not installed')
    pip install pydantic==2.5.0

print('✅ All dependencies verified!')
"
}

# Setup .env
setup_env() {
    echo -e "${YELLOW}⚙️  Setting up configuration...${NC}"

    if [ ! -f ".env" ]; then
        cp .env.example .env
        echo -e "${GREEN}✅ Created .env file${NC}"
        echo -e "${YELLOW}⚠️  Please edit .env file with your bot credentials!${NC}"
        echo ""
        echo "Required settings:"
        echo "  BOT_TOKEN=your_telegram_bot_token"
        echo "  OWNER_ID=your_telegram_user_id"
        echo ""
        read -p "Press Enter after configuring .env to continue..."
    else
        echo -e "${GREEN}✅ .env file already exists${NC}"
    fi
}

# Setup 24/7 operation
setup_247() {
    echo -e "${YELLOW}🔄 Setting up 24/7 operation...${NC}"

    case $OS in
        "termux")
            # Install termux-services and cronie
            pkg install -y termux-services cronie

            # Create boot script
            mkdir -p ~/.termux/boot
            cat > ~/.termux/boot/start_casino.sh << EOF
#!/data/data/com.termux/files/usr/bin/sh
cd $PROJECT_DIR
./start.sh
EOF
            chmod +x ~/.termux/boot/start_casino.sh

            # Start cronie
            crond

            echo -e "${GREEN}✅ Termux 24/7 setup complete${NC}"
            ;;
        "ubuntu"|"debian")
            # Setup systemd service
            sudo useradd -r -s /bin/false casino 2>/dev/null || true
            sudo mkdir -p "$BOT_DIR"
            sudo cp -r . "$BOT_DIR/"
            sudo chown -R casino:casino "$BOT_DIR"
            sudo chmod +x "$BOT_DIR/start.sh"

            # Update service file paths
            sudo sed -i "s|/home/casino/casino_bot|$BOT_DIR|g" casino-bot.service
            sudo cp casino-bot.service /etc/systemd/system/
            sudo systemctl daemon-reload
            sudo systemctl enable casino-bot

            echo -e "${GREEN}✅ Systemd service installed${NC}"
            echo "Run: sudo systemctl start casino-bot"
            ;;
        "macos")
            # Create launch agent
            mkdir -p ~/Library/LaunchAgents
            cat > ~/Library/LaunchAgents/com.casino.bot.plist << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.casino.bot</string>
    <key>ProgramArguments</key>
    <array>
        <string>$PROJECT_DIR/start.sh</string>
    </array>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>$PROJECT_DIR/casino_bot.log</string>
    <key>StandardErrorPath</key>
    <string>$PROJECT_DIR/casino_bot_error.log</string>
</dict>
</plist>
EOF
            launchctl load ~/Library/LaunchAgents/com.casino.bot.plist
            echo -e "${GREEN}✅ Launch agent installed${NC}"
            ;;
        "windows")
            echo -e "${YELLOW}For Windows 24/7:${NC}"
            echo "1. Open Task Scheduler"
            echo "2. Create new task"
            echo "3. Set trigger: At startup"
            echo "4. Set action: Start program -> $PROJECT_DIR\\start.bat"
            ;;
    esac
}

# Main setup
main() {
    install_dependencies
    setup_python
    setup_env
    setup_247

    echo ""
    echo -e "${GREEN}🎉 Setup complete!${NC}"
    echo -e "${BLUE}📁 Bot installed in: $BOT_DIR${NC}"
    echo ""
    echo "To start the bot:"
    case $OS in
        "termux")
            echo "  cd $BOT_DIR && ./start.sh"
            echo "Or it will start automatically on boot"
            ;;
        "ubuntu"|"debian")
            echo "  sudo systemctl start casino-bot"
            ;;
        "macos")
            echo "  Bot starts automatically"
            ;;
        "windows")
            echo "  cd $BOT_DIR && start.bat"
            ;;
    esac

    echo ""
    echo -e "${BLUE}📚 Documentation: README.md${NC}"
    echo -e "${BLUE}🔧 Admin panel: /admin in Telegram${NC}"
}

# Run main setup
main "$@"