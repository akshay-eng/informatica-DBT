#!/bin/bash

set -e

echo "🔧 Creating Python virtual environment..."
python3 -m venv .venv
source .venv/bin/activate

echo "📦 Installing Python requirements..."
pip3 install --upgrade pip
pip3 install -r requirements.txt

echo "source .venv/bin/activate"
