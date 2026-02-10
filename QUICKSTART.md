# 🚀 HIZLI BAŞLANGIÇ REHBERİ

## 📦 Kurulum (3 Adım)

### 1. Dosyaları İndirin ve Çıkarın
```bash
tar -xzf myf_ai_v2_enhanced.tar.gz
cd myf_ai_enhanced
```

### 2. Kurulum Scriptini Çalıştırın
```bash
chmod +x install.sh
./install.sh
```

### 3. Uygulamayı Başlatın
```bash
chmod +x start.sh
./start.sh
```

Tarayıcınızda açın: **http://localhost:5000**

---

## 🎯 İlk Kullanım

### Vatandaş Olarak Giriş
1. İsim soyisim girin
2. **"👤 Vatandaş Girişi"** butonuna tıklayın
3. Konum izni verin (önemli!)
4. Mesaj göndermeye başlayın

### Yetkili Olarak Giriş
1. İsim girin
2. **"🚑 Yetkili Girişi"** detaylarını açın
3. Şifre: `myf123`
4. **"🚑 Yetkili Girişi"** butonuna tıklayın
5. Ekstra panellere erişin

---

## 🗺️ Harita Kullanımı

1. Üst bar'da **🗺️** butonuna tıklayın
2. Filtreleme yapın:
   - **Hepsi**: Tüm mesajlar
   - **Kritik**: Sadece acil durumlar
   - **🔥**: Isı haritası (yoğunluk)
3. Marker'lara tıklayarak detay görün
4. Haritayı zoom/pan yapın

---

## 📊 İstatistikler

1. Üst bar'da **📊** butonuna tıklayın
2. Grafikleri görüntüleyin:
   - Öncelik dağılımı (pasta)
   - Saatlik trend (çizgi)
   - Şehir bazlı analiz

---

## 🚪 Grup Sohbet Odaları

1. **🚪 Odalar** butonuna tıklayın
2. Bir oda seçin (şehir/bölge bazlı)
3. Sadece o odadaki mesajları görün
4. Başka bir odaya geçebilirsiniz

---

## 🚑 Yetkili Özellikleri

### Toplu Mesaj Gönderme
1. Sol üst **🚑** butonuna tıklayın
2. Mesajınızı yazın
3. **Gönder** butonuna tıklayın
4. Tüm kullanıcılara gönderilir

### Görev Oluşturma
1. Yetkili panelinde **"Görev Oluştur"** bölümüne gidin
2. Görev tipini seçin
3. Açıklama yazın
4. Atanacak kişiyi belirtin
5. **Oluştur** butonuna tıklayın

### Rapor İndirme
1. Yetkili panelinde
2. **📥 Rapor** butonuna tıklayın
3. `.txt` dosyası indirilir
4. Detaylı istatistikler içerir

---

## ⚡ Hızlı Aksiyonlar

Ana ekranda 6 hızlı buton:

| Buton | İşlev |
|-------|-------|
| ✅ Güvendeyim | Güvenli durumunuzu bildirin |
| 🆘 Acil | Acil yardım mesajı |
| 📍 Konum | Konumunuzu paylaşın |
| 🍞 Gıda | Gıda ihtiyacı |
| 💧 Su | Su ihtiyacı |
| 🏥 Tıbbi | Tıbbi yardım |

---

## 🎤 Sesli Mesaj

1. 🎤 butonuna **basılı tutun**
2. Konuşun
3. Bırakın
4. Otomatik gönderilir

---

## 📷 Fotoğraf Gönderme

1. 📷 butonuna tıklayın
2. Kamera açılır
3. 📸 ile çekin
4. Otomatik gönderilir

---

## 🌐 Offline Mod

- Bağlantı kesilirse mesajlar **kuyruğa** alınır
- Bağlantı gelince **otomatik** gönderilir
- Bildirim alırsınız

---

## 🔧 Sorun Giderme

### Port 5000 kullanımda hatası
```bash
# Farklı port kullanın
# app.py'de değiştirin:
socketio.run(app, host='0.0.0.0', port=8080)
```

### Paket yükleme hatası
```bash
pip install --upgrade pip
pip install -r requirements.txt --no-cache-dir
```

### Konum alınamıyor
- Tarayıcıda konum iznini kontrol edin
- HTTPS kullanın (production'da)

### Harita açılmıyor
- JavaScript console'u kontrol edin (F12)
- İnternet bağlantınızı kontrol edin (CDN'ler için)

---

## 📱 Mobil Kullanım

- Mobil tarayıcıdan erişin
- "Ana ekrana ekle" seçeneğini kullanın
- PWA gibi çalışır
- Touch gesture desteği var

---

## 🎨 Özelleştirme

### Renkleri Değiştirme
`static/css/styles.css` dosyasında:
```css
:root {
    --accent: #38bdf8;  /* Ana renk */
    --emergency: #ef4444;  /* Acil durum */
    --safe: #22c55e;  /* Güvenli */
}
```

### Yetkili Şifresini Değiştirme
`app.py` dosyasında:
```python
ADMIN_PASS_HASH = hashlib.sha256("yeni_sifre".encode()).hexdigest()
```

---

## 💡 İpuçları

1. **GPS'i açık tutun** - Konum takibi önemli
2. **Batarya** - Tasarruf modunu kullanın
3. **Offline mod** - Bağlantı kopsa da mesaj gönderebilirsiniz
4. **Profil bilgisi** - Kan grubu eklemeyi unutmayın
5. **Hızlı butonlar** - Acil durumda pratik

---

## 📞 Destek

Sorunlarınız için:
- README.md dosyasını okuyun
- GitHub issues açın (varsa)
- Yetkiliyle iletişime geçin

---

## ⚠️ ÖNEMLİ UYARILAR

- ✅ Bu sistem **eğitim amaçlı**dır
- ✅ Gerçek afetlerde **test edilmeden kullanmayın**
- ✅ Resmi kriz yönetim sistemleriyle **entegre** edin
- ✅ Veritabanını **düzenli yedekleyin**
- ✅ Güvenlik ayarlarını **production'da sıkılaştırın**

---

**Başarılar! 🚀**
