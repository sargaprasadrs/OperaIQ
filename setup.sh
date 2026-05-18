#!/bin/bash
# OperaiQ Development Setup Script

set -e

echo "OperaiQ Development Environment Setup"
echo "=========================================="
echo ""

# Check prerequisites
echo "Checking prerequisites..."
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is not installed"
    exit 1
fi

if ! command -v node &> /dev/null; then
    echo "Node.js is not installed"
    exit 1
fi

echo "Prerequisites check passed"
echo ""

# Backend setup
echo "⚙️ Setting up Backend..."
cd backend

# Create virtual environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "Virtual environment created"
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
echo "Backend dependencies installed"

# Copy env file
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "Created .env file (update with your API keys)"
fi

cd ..

# Frontend setup
echo ""
echo "🎨 Setting up Frontend..."
cd frontend

# Install dependencies
npm install
echo "Frontend dependencies installed"

# Copy env file
if [ ! -f ".env.local" ]; then
    cp .env.example .env.local
    echo "Created .env.local file"
fi

cd ..

echo ""
echo "Setup complete"
echo ""
echo "Next steps:"
echo "1. Update backend/.env with your GEMINI_API_KEY"
echo "2. Start backend: cd backend && source venv/bin/activate && python main.py"
echo "3. Start frontend: cd frontend && npm run dev"
echo "4. Open http://localhost:3000 in your browser"
echo ""
echo "For Docker setup: docker-compose up"
