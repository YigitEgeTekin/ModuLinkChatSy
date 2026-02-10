# MYF AI v2.0 - Gelişmiş Kriz Yönetim Sistemi

## 🚀 Yeni Özellikler

### 1. Gerçek Zamanlı Harita ve Görselleştirme
- ✅ Canlı konum takibi
- ✅ Isı haritası (yoğunluk analizi)
- ✅ Öncelik bazlı filtreleme
- ✅ Güvenli/Tehlikeli bölge işaretleme
- ✅ Acil durum marker'ları

### 2. Grup Sohbet ve Odalar
- ✅ Şehir/bölge bazlı sohbet odaları
- ✅ Otomatik oda ataması
- ✅ Kullanıcı sayacı
- ✅ Oda geçişi

### 3. Özel Mesajlaşma
- ✅ Yetkili ↔ Vatandaş özel mesaj
- ✅ Offline mesaj kuyruğu
- ✅ Mesaj bildirimleri

### 4. Gelişmiş AI ve Analiz
- ✅ Sentiment analizi (panik/sakin)
- ✅ Aciliyet skoru (0-100)
- ✅ Gelişmiş kategorizasyon
- ✅ Trend analizi

### 5. İstatistiksel Dashboard
- ✅ Öncelik dağılımı grafiği
- ✅ Saatlik mesaj trendi
- ✅ Şehir bazlı analiz
- ✅ Gerçek zamanlı güncelleme

### 6. Görev Yönetimi (Yetkililer için)
- ✅ Görev oluşturma
- ✅ Görev atama
- ✅ Durum takibi
- ✅ Tamamlanma yüzdesi

### 7. Kaynak Yönetimi
- ✅ Ambulans takibi
- ✅ UMKE konumu
- ✅ İtfaiye lokasyonu
- ✅ Kapasite bilgisi

### 8. Offline Mod
- ✅ Bağlantı koptuğunda mesaj kuyruğu
- ✅ Otomatik yeniden gönderim
- ✅ Offline bildirimleri

### 9. Toplu Mesaj Sistemi
- ✅ Tüm kullanıcılara duyuru
- ✅ Bölge bazlı mesaj
- ✅ Özel hedefleme

### 10. Kullanıcı Profilleri
- ✅ Kan grubu bilgisi
- ✅ Tıbbi geçmiş
- ✅ Acil durum iletişimi
- ✅ Çoklu dil desteği

### 11. Veritabanı Entegrasyonu
- ✅ SQLite veritabanı
- ✅ Mesaj geçmişi
- ✅ Kullanıcı kayıtları
- ✅ Görev kayıtları
- ✅ Kaynak durumları

### 12. Gelişmiş Raporlama
- ✅ Detaylı rapor indirme
- ✅ Şehir bazlı dağılım
- ✅ Kritik mesaj listesi
- ✅ Görev özeti

## 📦 Kurulum

### Gereksinimler
```bash
Python 3.8+
```

### Adımlar

1. Klasöre gidin:
```bash
cd myf_ai_enhanced
```

2. Gerekli paketleri yükleyin:
```bash
pip install -r requirements.txt
```

3. Uygulamayı başlatın:
```bash
python app.py
```

4. Tarayıcıda açın:
```
http://localhost:5000
```

## 🔐 Giriş Bilgileri

- **Vatandaş Girişi**: İsim ile doğrudan giriş
- **Yetkili Girişi**: Şifre = `myf123`

## 📊 API Endpoint'leri

- `GET /` - Ana sayfa
- `GET /admin` - Yönetici paneli (geliştirilecek)
- `GET /api/statistics` - İstatistiksel veri
- `GET /api/heatmap` - Isı haritası verileri
- `GET /api/zones` - Güvenli/Tehlikeli bölgeler
- `GET /api/resources` - Kaynak durumları
- `GET /download_report` - Rapor indirme

## 🎮 Socket.IO Events

### Client → Server
- `register` - Kullanıcı kaydı
- `message` - Mesaj gönderme
- `voice_message` - Sesli mesaj
- `emergency_alert` - Acil durum
- `join_room` - Odaya katılma
- `leave_room` - Odadan ayrılma
- `private_message` - Özel mesaj
- `create_task` - Görev oluşturma
- `update_task_status` - Görev güncelleme
- `update_resource` - Kaynak güncelleme
- `broadcast_message` - Toplu mesaj
- `add_zone` - Bölge ekleme
- `update_location` - Konum güncelleme

### Server → Client
- `message` - Yeni mesaj
- `emergency_alert` - Acil durum bildirimi
- `update_stats` - İstatistik güncellemesi
- `groups_update` - Grup güncellemesi
- `task_assigned` - Görev ataması
- `task_status_updated` - Görev durumu
- `resource_updated` - Kaynak güncellendi
- `zone_added` - Yeni bölge
- `private_message` - Özel mesaj
- `system_message` - Sistem mesajı

## 🗂️ Veritabanı Şeması

### users
- id, username, blood_type, medical_info, emergency_contact, language, created_at

### messages
- id, username, message_type, content, priority, category, latitude, longitude, city, district, room, timestamp

### tasks
- id, assigned_to, task_type, description, status, priority, latitude, longitude, created_by, created_at, completed_at

### resources
- id, resource_type, name, status, latitude, longitude, city, capacity, updated_at

### zones
- id, zone_type, name, description, latitude, longitude, radius, created_at

## 🎨 Özelleştirme

### CSS Değişkenleri
```css
:root {
    --bg: #0f172a;
    --chat: #1e293b;
    --text: #f8fafc;
    --accent: #38bdf8;
    --emergency: #ef4444;
    --safe: #22c55e;
    --help: #f59e0b;
}
```

## 🔧 Yapılandırma

`app.py` dosyasında:
```python
# Yetkili şifresi
ADMIN_PASS_HASH = hashlib.sha256("myf123".encode()).hexdigest()

# Secret key
app.config['SECRET_KEY'] = 'your-secret-key'

# Port
socketio.run(app, host='0.0.0.0', port=5000)
```

## 📱 Mobil Uyumluluk

- ✅ Responsive tasarım
- ✅ Touch olayları
- ✅ PWA desteği (eklenebilir)
- ✅ Mobil menüler

## 🚀 Production Notları

1. **Güvenlik**:
   - SECRET_KEY değiştirin
   - Yetkili şifresini güçlendirin
   - HTTPS kullanın
   - CORS ayarlarını yapılandırın

2. **Veritabanı**:
   - PostgreSQL/MySQL'e geçin
   - Düzenli yedekleme
   - Index optimizasyonu

3. **Performans**:
   - Redis cache
   - Load balancer
   - CDN kullanımı
   - Message queue (RabbitMQ/Kafka)

4. **Monitoring**:
   - Log sistemi
   - Hata takibi (Sentry)
   - Uptime monitoring

## 📝 Lisans

Bu proje eğitim amaçlı geliştirilmiştir.

## 🤝 Katkıda Bulunma

1. Fork yapın
2. Feature branch oluşturun (`git checkout -b feature/amazing`)
3. Commit yapın (`git commit -m 'Add amazing feature'`)
4. Push edin (`git push origin feature/amazing`)
5. Pull Request açın

## 📧 İletişim

Sorularınız için: [email korunuyor]

---

**Not**: Bu sistem gerçek afet durumlarında kullanılmadan önce kapsamlı testlerden geçirilmeli ve profesyonel denetimden geçmelidir.
