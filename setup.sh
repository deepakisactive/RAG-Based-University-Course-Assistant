#!/bin/bash
set -e

echo "============================================"
echo " UniRAG - University Course Assistant Setup"
echo "============================================"
echo ""

# Check Python
if ! command -v python3 &>/dev/null; then
    echo "[ERROR] Python 3 not found. Install Python 3.10+ from python.org"
    exit 1
fi
echo "[OK] Python found: $(python3 --version)"

# Create venv
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
    echo "[OK] Virtual environment created"
else
    echo "[OK] Virtual environment already exists"
fi

# Activate
source .venv/bin/activate

# Install
echo ""
echo "Installing dependencies (may take a few minutes on first run)..."
pip install -r requirements.txt -q
echo "[OK] Dependencies installed"

# .env
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "[OK] Created .env — please add your GROQ_API_KEY"
else
    echo "[OK] .env already exists"
fi

# Dirs
mkdir -p logs outputs

echo ""
echo "============================================"
echo " Setup complete!"
echo ""
echo " Next steps:"
echo " 1. Edit .env and add your GROQ_API_KEY"
echo "    (free key at https://console.groq.com)"
echo ""
echo " 2. Run the dashboard:"
echo "    streamlit run app.py"
echo ""
echo " 3. Or try demo (no API key needed):"
echo "    python demo.py"
echo "============================================"
