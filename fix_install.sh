#!/bin/bash

echo "🔧 MYF AI v2.0 - Hızlı Düzeltme"
echo "================================"
echo ""

# Gevent kur
echo "📦 Gevent kuruluyor..."
pip3 install gevent==23.9.1 gevent-websocket==0.10.1

# Diğer paketler
echo "📦 Diğer paketler kontrol ediliyor..."
pip3 install Flask==3.0.0
pip3 install flask-socketio==5.3.5
pip3 install pytz==2023.3
pip3 install python-socketio==5.10.0

echo ""
echo "✅ Kurulum tamamlandı!"
echo ""
echo "Şimdi başlatın:"
echo "  python3 app.py"
echo ""
