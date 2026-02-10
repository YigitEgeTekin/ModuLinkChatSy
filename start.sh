#!/bin/bash

echo "=================================="
echo "🚨 MYF AI v2.0 Başlatılıyor..."
echo "=================================="
echo ""

# Virtual environment kontrolü
if [ ! -d "venv" ]; then
    echo "⚠️  Virtual environment bulunamadı!"
    echo "Önce kurulum yapın: ./install.sh"
    exit 1
fi

# Activate
source venv/bin/activate

# Veritabanı kontrolü
if [ ! -f "myf_crisis.db" ]; then
    echo "📊 İlk çalıştırma - Veritabanı oluşturulacak..."
fi

echo "🚀 Sunucu başlatılıyor..."
echo ""
echo "=================================="
echo "Adresler:"
echo "  Ana Sayfa:  http://localhost:5000"
echo "  Admin:      http://localhost:5000/admin"
echo ""
echo "Yetkili Şifresi: myf123"
echo "=================================="
echo ""

python app.py
