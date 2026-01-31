#!/bin/bash

# Casino Bot Auto-Restart Script
# This script ensures the bot restarts automatically if it crashes

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_FILE="$PROJECT_DIR/casino_bot.log"
PID_FILE="$PROJECT_DIR/casino_bot.pid"
MAX_CRASHES=10
CRASH_WINDOW=300  # 5 minutes

cd "$PROJECT_DIR"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}🎰 Casino Bot - Auto-Restart Manager${NC}"
echo "========================================"
echo "Project Directory: $PROJECT_DIR"
echo "Log File: $LOG_FILE"
echo ""

# Check if .env exists
if [ ! -f "$PROJECT_DIR/.env" ]; then
    echo -e "${RED}❌ Error: .env file not found!${NC}"
    echo "Please create .env file using .env.example as template"
    exit 1
fi

echo -e "${GREEN}✅ Configuration found${NC}"

# Check Python
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Error: Python3 not found!${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version)
echo -e "${GREEN}✅ Using: $PYTHON_VERSION${NC}"

# Install dependencies if needed
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}📦 Creating virtual environment...${NC}"
    python3 -m venv venv
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r requirements.txt
    echo -e "${GREEN}✅ Virtual environment ready${NC}"
else
    source venv/bin/activate
    echo -e "${GREEN}✅ Virtual environment activated${NC}"
fi

echo ""

# Function to handle crashes
handle_crash() {
    crash_count=$1
    echo -e "${RED}❌ Bot crashed (Crash #$crash_count)${NC}"
    
    if [ $crash_count -ge $MAX_CRASHES ]; then
        echo -e "${RED}❌ Maximum crash limit reached ($MAX_CRASHES)${NC}"
        echo "Please check the log file for errors:"
        echo "  tail -f $LOG_FILE"
        exit 1
    fi
    
    sleep_time=$((5 * crash_count))
    echo "⏳ Waiting ${sleep_time}s before restart..."
    sleep $sleep_time
}

# Main loop
crash_count=0
last_crash_time=0

while true; do
    current_time=$(date +%s)
    
    # Reset crash counter if outside crash window
    if [ $((current_time - last_crash_time)) -gt $CRASH_WINDOW ]; then
        crash_count=0
    fi
    
    last_crash_time=$current_time
    crash_count=$((crash_count + 1))
    
    echo -e "${YELLOW}🚀 Starting Casino Bot... (Attempt #$crash_count)${NC}"
    echo "Timestamp: $(date '+%Y-%m-%d %H:%M:%S')"
    echo "========================================"
    
    # Run bot
    python3 main.py
    exit_code=$?
    
    echo ""
    echo -e "${RED}🔴 Bot stopped with exit code: $exit_code${NC}"
    
    if [ $exit_code -eq 0 ]; then
        echo -e "${GREEN}✅ Bot stopped gracefully${NC}"
        break
    fi
    
    # Handle crash
    handle_crash $crash_count
    echo ""
done

echo -e "${GREEN}🎰 Casino Bot Manager - Exit${NC}"
