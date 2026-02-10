#!/bin/bash

echo "=================================="
echo "MYF AI v2.0 - Kurulum Scripti"
echo "=================================="
echo ""

# Python kontrolü
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 bulunamadı!"
    echo "Lütfen Python 3.8 veya üstünü yükleyin."
    exit 1
fi

echo "✅ Python bulundu: $(python3 --version)"
echo ""

# Virtual environment oluştur
echo "📦 Virtual environment oluşturuluyor..."
python3 -m venv venv

# Activate
echo "🔧 Virtual environment aktifleştiriliyor..."
source venv/bin/activate

# Paketleri yükle
echo "📥 Gerekli paketler yükleniyor..."
pip install --upgrade pip

echo "  → Flask..."
pip install Flask==3.0.0

echo "  → gevent (eventlet yerine)..."
pip install gevent==23.9.1
pip install gevent-websocket==0.10.1

echo "  → flask-socketio..."
pip install flask-socketio==5.3.5

echo "  → pytz..."
pip install pytz==2023.3

echo "  → python-socketio..."
pip install python-socketio==5.10.0

echo ""
echo "=================================="
echo "✅ Kurulum tamamlandı!"
echo "=================================="
echo ""
echo "Uygulamayı başlatmak için:"
echo "  1. source venv/bin/activate"
echo "  2. python app.py"
echo ""
echo "veya doğrudan:"
echo "  ./start.sh"
echo ""
