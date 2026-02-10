# 🔧 HATA ÇÖZÜMÜ - ModuleNotFoundError: distutils

## ❌ Hata Açıklaması

```
ModuleNotFoundError: No module named 'distutils'
```

Bu hata Python 3.12+ sürümlerinde `distutils` modülünün kaldırılması nedeniyle oluşur.

---

## ✅ ÇÖZÜM 1: Güncellenmiş Paketler (ÖNERİLEN)

Projeyi güncellenmiş haliyle kullanın. Artık **gevent** kullanıyoruz (eventlet yerine).

### Adımlar:

```bash
# 1. Eski virtual environment varsa silin
rm -rf venv/

# 2. Yeni kurulum
./install.sh

# 3. Başlatın
./start.sh
```

**requirements.txt** artık şöyle:
```
Flask==3.0.0
flask-socketio==5.3.5
gevent==23.9.1
gevent-websocket==0.10.1
pytz==2023.3
python-socketio==5.10.0
```

---

## ✅ ÇÖZÜM 2: Manuel Kurulum

```bash
# Virtual environment oluştur
python3 -m venv venv
source venv/bin/activate

# Güncellenmiş paketleri yükle
pip install --upgrade pip
pip install Flask==3.0.0
pip install flask-socketio==5.3.5
pip install gevent==23.9.1
pip install gevent-websocket==0.10.1
pip install pytz==2023.3
pip install python-socketio==5.10.0

# Başlat
python app.py
```

---

## ✅ ÇÖZÜM 3: Python Versiyonu

Eğer Python 3.12 kullanıyorsanız, Python 3.11 veya 3.10'a geçebilirsiniz:

```bash
# Python versiyonunu kontrol edin
python3 --version

# Pyenv ile farklı versiyon kurabilirsiniz
pyenv install 3.11.7
pyenv local 3.11.7
```

---

## 🔍 Değişiklikler

### app.py
**Eski:**
```python
import eventlet
eventlet.monkey_patch()
```

**Yeni:**
```python
from gevent import monkey
monkey.patch_all()
```

**SocketIO:**
```python
socketio = SocketIO(app, async_mode='gevent', ...)
```

---

## 📊 Performans Karşılaştırması

| Özellik | eventlet | gevent |
|---------|----------|---------|
| WebSocket | ✅ | ✅ |
| Stabilite | ⚠️ | ✅ |
| Python 3.12+ | ❌ | ✅ |
| Aktif Geliştirme | ⚠️ | ✅ |

---

## ⚡ Hızlı Test

```bash
# Başlatıldıktan sonra
curl http://localhost:5000

# Çıktı olmalı:
# <!DOCTYPE html>
# <html lang="tr">
```

Eğer çalışıyorsa ✅ başarılı!

---

## 🆘 Hala Hata Alıyorsanız

### 1. Port çakışması:
```bash
# Port 5000 kullanımda
lsof -i :5000
kill -9 <PID>

# veya farklı port kullanın
# app.py'de değiştirin: port=8080
```

### 2. Permission denied:
```bash
chmod +x install.sh start.sh
```

### 3. Pip cache sorunu:
```bash
pip cache purge
pip install -r requirements.txt --no-cache-dir
```

---

## 📝 Kontrol Listesi

- [ ] Python 3.8 - 3.11 kullanıyorum
- [ ] Virtual environment oluşturdum
- [ ] Güncellenmiş requirements.txt kullanıyorum
- [ ] gevent yüklü (pip list | grep gevent)
- [ ] Port 5000 boş
- [ ] Script'ler executable (chmod +x)

---

## ✅ Başarı Kontrolü

Terminal çıktısı şöyle olmalı:

```
==================================
🚨 MYF AI - GELİŞMİŞ KRİZ YÖNETİM SİSTEMİ v2.0
==================================
📡 Sunucu başlatılıyor...
🌐 Ana Adres: http://0.0.0.0:5000
🔐 Admin Panel: http://0.0.0.0:5000/admin
🔐 Yetkili şifresi: myf123
==================================
```

Tarayıcıda: http://localhost:5000 ✅

---

**Sorun devam ederse lütfen şu bilgileri paylaşın:**
- Python versiyonu: `python3 --version`
- İşletim sistemi: `uname -a`
- Hata mesajının tamamı
- pip list çıktısı: `pip list`
