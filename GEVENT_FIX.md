# 🚨 HIZLI ÇÖZÜM - gevent Hatası

## Hata:
```
ModuleNotFoundError: No module named 'gevent'
```

---

## ✅ ÇÖZÜM 1: Hızlı Kurulum (ÖNERİLEN)

```bash
# 1. Eski venv'i sil
rm -rf venv/

# 2. Yeniden kur
./install.sh

# 3. Başlat
./start.sh
```

---

## ✅ ÇÖZÜM 2: Manuel Kurulum

```bash
# Virtual environment oluştur
python3 -m venv venv
source venv/bin/activate

# Paketleri tek tek kur
pip install Flask==3.0.0
pip install gevent==23.9.1
pip install gevent-websocket==0.10.1
pip install flask-socketio==5.3.5
pip install pytz==2023.3
pip install python-socketio==5.10.0

# Başlat
python app.py
```

---

## ✅ ÇÖZÜM 3: Global Kurulum (venv olmadan)

```bash
# Doğrudan sisteme kur
pip3 install gevent==23.9.1
pip3 install gevent-websocket==0.10.1
pip3 install Flask==3.0.0
pip3 install flask-socketio==5.3.5
pip3 install pytz==2023.3
pip3 install python-socketio==5.10.0

# Başlat
python3 app.py
```

---

## ✅ ÇÖZÜM 4: Tek Komut

```bash
pip3 install gevent gevent-websocket Flask flask-socketio pytz python-socketio && python3 app.py
```

---

## 🔍 Kontrol Et

Kurulum başarılı mı kontrol et:

```bash
python3 -c "import gevent; print('✅ gevent yüklü:', gevent.__version__)"
```

Çıktı olmalı:
```
✅ gevent yüklü: 23.9.1
```

---

## 🚀 Başlatma

Kurulum sonrası:

```bash
python3 app.py
```

Görmeli siniz:
```
==================================
🚨 MYF AI - GELİŞMİŞ KRİZ YÖNETİM SİSTEMİ v2.0
==================================
📡 Sunucu başlatılıyor...
🌐 Ana Adres: http://0.0.0.0:5000
```

Tarayıcıda: **http://localhost:5000**

---

## ❓ Sorun Devam Ederse

### Python versiyonu kontrolü:
```bash
python3 --version
# Python 3.8+ olmalı
```

### Pip güncellemesi:
```bash
pip3 install --upgrade pip
```

### Cache temizleme:
```bash
pip3 cache purge
```

### Tamamen temiz kurulum:
```bash
rm -rf venv/
rm -rf __pycache__/
rm -rf *.pyc
./install.sh
```

---

## 📝 Neden gevent?

- ❌ **eventlet** → Python 3.12+ ile uyumsuz
- ✅ **gevent** → Daha stabil, güncel, Python 3.12+ uyumlu

Aynı işlevsellik, daha iyi performans!

---

## 💡 İpucu

Virtual environment kullanmak en iyisidir:

```bash
# Her zaman venv içinde çalış
source venv/bin/activate

# Deactivate için
deactivate
```

---

**Sorun çözüldü mü? Başlatın! 🚀**

```bash
./start.sh
```
