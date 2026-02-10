from gevent import monkey
monkey.patch_all()

from flask import Flask, render_template, request, send_file, jsonify
from flask_socketio import SocketIO, send, emit, join_room, leave_room
from datetime import datetime, timedelta
import json, pytz, os, hashlib, sqlite3
from collections import defaultdict
import threading

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'myf_ai_authorized_2026_CHANGE_THIS')
socketio = SocketIO(app, cors_allowed_origins="*", max_http_buffer_size=50000000, async_mode='gevent')

TR_TZ = pytz.timezone('Europe/Istanbul')

# GÜVENLİK: Hash'lenmiş şifre kullanımı
ADMIN_PASS_HASH = hashlib.sha256("myf123".encode()).hexdigest()

def verify_password(password):
    """Şifre doğrulama fonksiyonu"""
    return hashlib.sha256(password.encode()).hexdigest() == ADMIN_PASS_HASH

# VERİTABANI BAŞLATMA
def init_db():
    """SQLite veritabanını başlat"""
    conn = sqlite3.connect('myf_crisis.db')
    c = conn.cursor()
    
    # Kullanıcılar tablosu
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE,
                  blood_type TEXT,
                  medical_info TEXT,
                  emergency_contact TEXT,
                  language TEXT DEFAULT 'tr',
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Mesajlar tablosu
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT,
                  message_type TEXT,
                  content TEXT,
                  priority TEXT,
                  category TEXT,
                  latitude REAL,
                  longitude REAL,
                  city TEXT,
                  district TEXT,
                  room TEXT,
                  timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Görevler tablosu
    c.execute('''CREATE TABLE IF NOT EXISTS tasks
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  assigned_to TEXT,
                  task_type TEXT,
                  description TEXT,
                  status TEXT DEFAULT 'pending',
                  priority TEXT,
                  latitude REAL,
                  longitude REAL,
                  created_by TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  completed_at TIMESTAMP)''')
    
    # Kaynaklar tablosu
    c.execute('''CREATE TABLE IF NOT EXISTS resources
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  resource_type TEXT,
                  name TEXT,
                  status TEXT DEFAULT 'available',
                  latitude REAL,
                  longitude REAL,
                  city TEXT,
                  capacity INTEGER,
                  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Güvenli/Tehlikeli bölgeler
    c.execute('''CREATE TABLE IF NOT EXISTS zones
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  zone_type TEXT,
                  name TEXT,
                  description TEXT,
                  latitude REAL,
                  longitude REAL,
                  radius INTEGER,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    conn.commit()
    conn.close()

init_db()

# GELİŞTİRİLMİŞ AI TRIAGE SİSTEMİ + SENTİMENT ANALİZİ
def ai_triage_advanced(text):
    """
    Gelişmiş AI analiz sistemi
    Returns: {"priority": str, "category": str, "confidence": float, "sentiment": str, "urgency_score": int}
    """
    if not text:
        return {"priority": "BELİRSİZ", "category": "BOŞ MESAJ", "confidence": 0.0, "sentiment": "neutral", "urgency_score": 0}
    
    text_upper = text.upper()
    priority = "NORMAL"
    category = "BİLGİ"
    confidence = 0.5
    sentiment = "neutral"
    urgency_score = 0
    
    # Sentiment analizi
    panic_words = ["KORKU", "PANİK", "ÖLÜYORUM", "YARDIM", "KURTARIN", "LUTFEN"]
    calm_words = ["GÜVENDE", "İYİYİM", "SORUN YOK", "TEŞEKKÜR"]
    
    if any(w in text_upper for w in panic_words):
        sentiment = "panic"
        urgency_score += 30
    elif any(w in text_upper for w in calm_words):
        sentiment = "calm"
    
    # KRİTİK DURUMLAR - Arama Kurtarma
    enkaz_keywords = ["ENKAZ", "SIKIŞTIM", "SES", "ALTINDAYIM", "YIKILDI", "ÇIKAMIYOR", 
                      "MAHSUR", "YARDIM", "KURTARIN", "KALDI", "GÖÇTÜ", "GÖÇÜK"]
    if any(k in text_upper for k in enkaz_keywords):
        priority = "KRİTİK"
        category = "ARAMA-KURTARMA"
        confidence = 0.9
        urgency_score = 100
    
    # KRİTİK DURUMLAR - Tıbbi Acil
    tibbi_keywords = ["KAN", "AMBULANS", "NEFES", "YARALI", "İLAÇ", "DOKTOR", 
                      "HASTANE", "AĞRI", "KALP", "BAYGIN", "KANAMA", "KIRILIK", "TRAVMA"]
    if any(k in text_upper for k in tibbi_keywords):
        priority = "KRİTİK"
        category = "TIBBİ YARDIM"
        confidence = 0.9
        urgency_score = max(urgency_score, 95)
    
    # ORTA ÖNCELİK - Lojistik İhtiyaçlar
    lojistik_keywords = ["AÇIM", "SU", "YEMEK", "BATTANİYE", "ÇADIR", "BATTANIYE",
                         "GİYSİ", "GIDA", "İHTİYAÇ", "YARDIM LAZIM", "SUSUZ"]
    if any(k in text_upper for k in lojistik_keywords):
        if priority != "KRİTİK":
            priority = "ORTA"
            category = "LOJİSTİK İHTİYAÇ"
            confidence = 0.7
            urgency_score = max(urgency_score, 60)
    
    # GÜVENLİ DURUM
    guvenli_keywords = ["GÜVENDE", "İYİYİM", "SORUN YOK", "GÜVENLİ", "EMNIYETTE", "GÜVENDEYIM"]
    if any(k in text_upper for k in guvenli_keywords):
        priority = "DÜŞÜK"
        category = "GÜVENLİ - DURUM BİLDİRİMİ"
        confidence = 0.8
        urgency_score = 10
    
    # ALTYAPI SORUNLARI
    altyapi_keywords = ["ELEKTRİK", "SU KESİK", "GAZ", "YOL KAPALI", "HASAR", "KAÇAK"]
    if any(k in text_upper for k in altyapi_keywords):
        if priority == "NORMAL":
            priority = "ORTA"
            category = "ALTYAPI HASAR"
            confidence = 0.6
            urgency_score = max(urgency_score, 50)
    
    # KONUM BİLDİRİMİ
    if "KONUM" in text_upper or "📍" in text:
        category = "KONUM BİLGİSİ"
        confidence = 1.0
    
    # YENİ: Yangın/Patlama
    yangin_keywords = ["YANGIN", "PATLAMA", "DUMAN", "ATE", "PARLAMA"]
    if any(k in text_upper for k in yangin_keywords):
        priority = "KRİTİK"
        category = "YANGIN/PATLAMA"
        confidence = 0.95
        urgency_score = 100
    
    return {
        "priority": priority, 
        "category": category,
        "confidence": confidence,
        "sentiment": sentiment,
        "urgency_score": urgency_score
    }

# GLOBAL VERİLER
stats = {
    "enkaz": 0, 
    "tibbi": 0, 
    "lojistik": 0, 
    "toplam_kullanici": 0,
    "guvenli": 0,
    "bekleyen": 0,
    "aktif_gorev": 0,
    "tamamlanan_gorev": 0
}

messages_history = []
active_users = {}  # {sid: {username, is_auth, join_time, room}}
user_locations = {}  # {username: {city, district, coords}}
rooms = defaultdict(set)  # {room_name: set(usernames)}
offline_queue = defaultdict(list)  # {username: [messages]}
resources = {}  # {resource_id: {type, name, status, coords}}

# YENİ: Çeviri sistemi
TRANSLATIONS = {
    'tr': {
        'welcome': 'Hoş geldiniz',
        'emergency': 'Acil Durum',
        'safe': 'Güvendeyim',
        'need_help': 'Yardıma ihtiyacım var'
    },
    'en': {
        'welcome': 'Welcome',
        'emergency': 'Emergency',
        'safe': 'I am safe',
        'need_help': 'I need help'
    },
    'ar': {
        'welcome': 'أهلا بك',
        'emergency': 'حالة طوارئ',
        'safe': 'أنا بأمان',
        'need_help': 'أحتاج للمساعدة'
    }
}

def translate(text, target_lang='tr'):
    """Basit çeviri - Gerçek projelerde Google Translate API kullanılabilir"""
    return TRANSLATIONS.get(target_lang, TRANSLATIONS['tr']).get(text, text)

@app.route('/')
def index():
    """Ana sayfa"""
    return render_template('index.html')

@app.route('/admin')
def admin_panel():
    """Yönetici paneli"""
    return render_template('admin.html')

@app.route('/api/statistics')
def get_statistics():
    """İstatistiksel veri API"""
    conn = sqlite3.connect('myf_crisis.db')
    c = conn.cursor()
    
    # Son 24 saatteki mesaj dağılımı
    c.execute('''SELECT priority, COUNT(*) 
                 FROM messages 
                 WHERE timestamp > datetime('now', '-24 hours')
                 GROUP BY priority''')
    priority_dist = dict(c.fetchall())
    
    # Şehir bazlı dağılım
    c.execute('''SELECT city, COUNT(*) 
                 FROM messages 
                 WHERE city IS NOT NULL 
                 GROUP BY city 
                 ORDER BY COUNT(*) DESC 
                 LIMIT 10''')
    city_dist = dict(c.fetchall())
    
    # Saatlik trend
    c.execute('''SELECT strftime('%H', timestamp) as hour, COUNT(*) 
                 FROM messages 
                 WHERE timestamp > datetime('now', '-24 hours')
                 GROUP BY hour 
                 ORDER BY hour''')
    hourly_trend = dict(c.fetchall())
    
    conn.close()
    
    return jsonify({
        'priority_distribution': priority_dist,
        'city_distribution': city_dist,
        'hourly_trend': hourly_trend,
        'current_stats': stats
    })

@app.route('/api/heatmap')
def get_heatmap_data():
    """Isı haritası için veri"""
    try:
        conn = sqlite3.connect('myf_crisis.db')
        c = conn.cursor()
        
        # Önce tabloyu kontrol et
        c.execute('''SELECT latitude, longitude, priority 
                     FROM messages 
                     WHERE latitude IS NOT NULL 
                     AND longitude IS NOT NULL
                     AND timestamp > datetime('now', '-6 hours')''')
        
        heatmap_points = []
        for row in c.fetchall():
            lat, lng, priority = row
            
            # Önceliğe göre ağırlık belirleme
            if priority == 'KRİTİK':
                weight = 1.0
            elif priority == 'ORTA':
                weight = 0.6
            elif priority == 'DÜŞÜK':
                weight = 0.3
            else:
                weight = 0.5
            
            heatmap_points.append({
                'lat': float(lat),
                'lng': float(lng),
                'priority': priority,
                'weight': weight
            })
        
        conn.close()
        
        print(f"🔥 Heatmap: {len(heatmap_points)} nokta döndürüldü")
        return jsonify(heatmap_points)
        
    except Exception as e:
        print(f"❌ Heatmap hatası: {str(e)}")
        return jsonify([]), 500

@app.route('/api/zones')
def get_zones():
    """Güvenli/Tehlikeli bölgeler"""
    conn = sqlite3.connect('myf_crisis.db')
    c = conn.cursor()
    
    c.execute('SELECT * FROM zones')
    zones_data = []
    for row in c.fetchall():
        zones_data.append({
            'id': row[0],
            'type': row[1],
            'name': row[2],
            'description': row[3],
            'lat': row[4],
            'lng': row[5],
            'radius': row[6]
        })
    
    conn.close()
    return jsonify(zones_data)

@app.route('/api/resources')
def get_resources():
    """Kaynak durumları (ambulans, UMKE, itfaiye vb.)"""
    conn = sqlite3.connect('myf_crisis.db')
    c = conn.cursor()
    
    c.execute('SELECT * FROM resources')
    resources_data = []
    for row in c.fetchall():
        resources_data.append({
            'id': row[0],
            'type': row[1],
            'name': row[2],
            'status': row[3],
            'lat': row[4],
            'lng': row[5],
            'city': row[6],
            'capacity': row[7]
        })
    
    conn.close()
    return jsonify(resources_data)

@app.route('/download_report')
def download_report():
    """Gelişmiş rapor indirme"""
    try:
        report_path = "myf_ai_raporu.txt"
        conn = sqlite3.connect('myf_crisis.db')
        c = conn.cursor()
        
        with open(report_path, "w", encoding="utf-8") as f:
            # Başlık
            f.write(f"{'='*70}\n")
            f.write(f"MYF AI - KRİZ YÖNETİM SİSTEMİ RAPORU\n")
            f.write(f"Rapor Tarihi: {datetime.now(TR_TZ).strftime('%d.%m.%Y %H:%M:%S')}\n")
            f.write(f"{'='*70}\n\n")
            
            # İstatistikler
            f.write(f"GENEL İSTATİSTİKLER\n")
            f.write(f"{'-'*70}\n")
            f.write(f"Toplam Kullanıcı: {stats['toplam_kullanici']}\n")
            f.write(f"Enkaz Altında: {stats['enkaz']}\n")
            f.write(f"Tıbbi Acil: {stats['tibbi']}\n")
            f.write(f"Lojistik İhtiyaç: {stats['lojistik']}\n")
            f.write(f"Güvenli Bildiren: {stats['guvenli']}\n")
            f.write(f"Aktif Görev: {stats['aktif_gorev']}\n")
            f.write(f"Tamamlanan Görev: {stats['tamamlanan_gorev']}\n\n")
            
            # Şehir bazlı dağılım
            c.execute('''SELECT city, COUNT(*) 
                        FROM messages 
                        WHERE city IS NOT NULL 
                        GROUP BY city 
                        ORDER BY COUNT(*) DESC''')
            f.write(f"ŞEHİR BAZLI DAĞILIM\n")
            f.write(f"{'-'*70}\n")
            for city, count in c.fetchall():
                f.write(f"{city}: {count} mesaj\n")
            f.write(f"\n")
            
            # Kritik mesajlar
            c.execute('''SELECT username, content, priority, city, timestamp 
                        FROM messages 
                        WHERE priority = 'KRİTİK' 
                        ORDER BY timestamp DESC 
                        LIMIT 50''')
            f.write(f"KRİTİK MESAJLAR (Son 50)\n")
            f.write(f"{'-'*70}\n")
            for row in c.fetchall():
                username, content, priority, city, timestamp = row
                f.write(f"[{timestamp}] {username} ({city}): {content[:100]}\n")
            f.write(f"\n")
            
            # Görevler
            c.execute('SELECT * FROM tasks ORDER BY created_at DESC LIMIT 30')
            f.write(f"GÖREVLER (Son 30)\n")
            f.write(f"{'-'*70}\n")
            for task in c.fetchall():
                f.write(f"ID: {task[0]} | {task[2]} | Durum: {task[4]} | Atanan: {task[1]}\n")
            
            f.write(f"\n{'='*70}\n")
            f.write(f"Rapor Sonu\n")
            f.write(f"{'='*70}\n")
        
        conn.close()
        return send_file(report_path, as_attachment=True, download_name=f"myf_rapor_{datetime.now(TR_TZ).strftime('%Y%m%d_%H%M')}.txt")
    
    except Exception as e:
        print(f"❌ Rapor oluşturma hatası: {str(e)}")
        return f"Rapor oluşturulamadı: {str(e)}", 500

@socketio.on('verify_auth')
def handle_verify_auth(data):
    """Yetkili şifre doğrulama"""
    password = data.get('password', '')
    is_valid = verify_password(password)
    emit('auth_response', {'success': is_valid})

@socketio.on('update_location')
def handle_update_location(data):
    """Kullanıcı lokasyon bilgilerini güncelle"""
    try:
        username = data.get('username')
        city = data.get('city', 'Bilinmiyor')
        district = data.get('district', 'Merkez')
        coords = data.get('coords', {})
        
        user_locations[username] = {
            'city': city,
            'district': district,
            'coords': coords,
            'group': f"{city} - {district}",
            'updated_at': datetime.now(TR_TZ).isoformat()
        }
        
        print(f"📍 Konum güncellendi: {username} -> {city} / {district}")
        
        # Tüm aktif grupları gönder
        groups = {}
        for uname, loc in user_locations.items():
            group_name = loc['group']
            if group_name not in groups:
                groups[group_name] = 0
            groups[group_name] += 1
        
        emit('groups_update', {'groups': groups}, broadcast=True)
        
    except Exception as e:
        print(f"❌ Lokasyon güncelleme hatası: {str(e)}")

@socketio.on('join_room')
def handle_join_room(data):
    """Kullanıcı bir odaya katıl (şehir/bölge bazlı)"""
    try:
        username = data.get('username')
        room_name = data.get('room', 'genel')
        
        join_room(room_name)
        rooms[room_name].add(username)
        
        if request.sid in active_users:
            active_users[request.sid]['room'] = room_name
        
        emit('system_message', {
            'text': f'{username} {room_name} odasına katıldı',
            'room': room_name
        }, room=room_name)
        
        print(f"🚪 {username} -> {room_name} odasına katıldı")
        
    except Exception as e:
        print(f"❌ Oda katılma hatası: {str(e)}")

@socketio.on('leave_room')
def handle_leave_room(data):
    """Kullanıcı odadan ayrıl"""
    try:
        username = data.get('username')
        room_name = data.get('room', 'genel')
        
        leave_room(room_name)
        if room_name in rooms and username in rooms[room_name]:
            rooms[room_name].remove(username)
        
        emit('system_message', {
            'text': f'{username} {room_name} odasından ayrıldı',
            'room': room_name
        }, room=room_name)
        
        print(f"🚪 {username} <- {room_name} odasından ayrıldı")
        
    except Exception as e:
        print(f"❌ Oda ayrılma hatası: {str(e)}")

@socketio.on('register')
def handle_register(data):
    """Kullanıcı kayıt"""
    try:
        username = data.get('username', 'Anonim')
        is_auth = data.get('is_auth', False)
        profile_data = data.get('profile', {})
        
        # Veritabanına kullanıcı ekle/güncelle
        conn = sqlite3.connect('myf_crisis.db')
        c = conn.cursor()
        c.execute('''INSERT OR REPLACE INTO users (username, blood_type, medical_info, emergency_contact, language)
                     VALUES (?, ?, ?, ?, ?)''',
                  (username, 
                   profile_data.get('blood_type'),
                   profile_data.get('medical_info'),
                   profile_data.get('emergency_contact'),
                   profile_data.get('language', 'tr')))
        conn.commit()
        conn.close()
        
        # Aktif kullanıcı listesine ekle
        active_users[request.sid] = {
            'username': username,
            'is_auth': is_auth,
            'join_time': datetime.now(TR_TZ),
            'room': 'genel'
        }
        
        # Default oda: genel
        join_room('genel')
        rooms['genel'].add(username)
        
        stats["toplam_kullanici"] = len(active_users)
        emit('update_stats', stats, broadcast=True)
        
        # Geçmiş mesajları gönder
        for msg in messages_history[-50:]:  # Son 50 mesaj
            emit('message', msg)
        
        # Offline kuyruğunu kontrol et
        if username in offline_queue:
            for queued_msg in offline_queue[username]:
                emit('message', queued_msg)
            offline_queue[username] = []
        
        system_msg = {
            'username': 'SİSTEM',
            'text': f'{"🚑 Yetkili" if is_auth else "👤 Vatandaş"} {username} sisteme katıldı.',
            'time': datetime.now(TR_TZ).strftime("%H:%M:%S"),
            'ai_result': {'priority': 'NORMAL', 'category': 'SİSTEM BİLDİRİMİ'}
        }
        
        emit('message', system_msg, broadcast=True)
        print(f"✅ {'Yetkili' if is_auth else 'Vatandaş'} bağlandı: {username}")
        
    except Exception as e:
        print(f"❌ Kayıt hatası: {str(e)}")

@socketio.on('disconnect')
def handle_disconnect():
    """Kullanıcı ayrılma"""
    try:
        if request.sid in active_users:
            user_info = active_users.pop(request.sid)
            username = user_info.get('username', 'Bilinmiyor')
            room_name = user_info.get('room', 'genel')
            
            # Odadan çıkar
            if room_name in rooms and username in rooms[room_name]:
                rooms[room_name].remove(username)
            
            stats["toplam_kullanici"] = len(active_users)
            emit('update_stats', stats, broadcast=True)
            print(f"👋 Kullanıcı ayrıldı: {username}")
    except Exception as e:
        print(f"❌ Disconnect hatası: {str(e)}")

@socketio.on('message')
def handle_message(data):
    """Normal mesaj işleme - Gelişmiş"""
    try:
        now = datetime.now(TR_TZ)
        username = data.get('username', 'Anonim')
        text = data.get('text', '')
        room_name = data.get('room', 'genel')
        coords = data.get('coords', {})
        location = data.get('location', {})
        
        # Zaman damgaları
        data.update({
            'time': now.strftime("%H:%M:%S"), 
            'full_date': now.strftime("%d.%m.%Y %H:%M:%S")
        })
        
        # Gelişmiş AI Analiz
        ai_result = ai_triage_advanced(text)
        data['ai_result'] = ai_result
        
        # İstatistik güncelleme
        category = ai_result.get('category', '')
        if "ARAMA-KURTARMA" in category:
            stats['enkaz'] += 1
        elif "TIBBİ" in category:
            stats['tibbi'] += 1
        elif "LOJİSTİK" in category:
            stats['lojistik'] += 1
        elif "GÜVENLİ" in category:
            stats['guvenli'] += 1
        
        # Veritabanına kaydet
        conn = sqlite3.connect('myf_crisis.db')
        c = conn.cursor()
        c.execute('''INSERT INTO messages (username, message_type, content, priority, category, 
                                          latitude, longitude, city, district, room)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                  (username, 'text', text, ai_result['priority'], category,
                   coords.get('lat'), coords.get('lng'),
                   location.get('city'), location.get('district'), room_name))
        conn.commit()
        conn.close()
        
        # Mesajı kaydet
        messages_history.append(data)
        
        # İstatistikleri güncelle
        emit('update_stats', stats, broadcast=True)
        
        # Mesajı odaya yayınla
        emit('message', data, room=room_name)
        
        # Log
        priority = ai_result.get('priority', 'N/A')
        urgency = ai_result.get('urgency_score', 0)
        print(f"📨 [{room_name}] {username} | {priority} (Aciliyet: {urgency}) | {category[:30]}")
        
    except Exception as e:
        print(f"❌ Mesaj işleme hatası: {str(e)}")
        emit('error', {'message': 'Mesaj gönderilemedi'})

@socketio.on('private_message')
def handle_private_message(data):
    """Özel mesaj (Yetkili ↔ Vatandaş)"""
    try:
        from_user = data.get('from')
        to_user = data.get('to')
        message = data.get('message')
        
        # Alıcıyı bul
        recipient_sid = None
        for sid, user_info in active_users.items():
            if user_info['username'] == to_user:
                recipient_sid = sid
                break
        
        if recipient_sid:
            emit('private_message', {
                'from': from_user,
                'message': message,
                'time': datetime.now(TR_TZ).strftime("%H:%M:%S")
            }, room=recipient_sid)
            
            emit('private_message_sent', {'status': 'success'})
            print(f"💬 Özel mesaj: {from_user} -> {to_user}")
        else:
            # Kullanıcı offline - kuyruğa ekle
            offline_queue[to_user].append({
                'from': from_user,
                'message': message,
                'time': datetime.now(TR_TZ).strftime("%H:%M:%S")
            })
            emit('private_message_sent', {'status': 'queued'})
            print(f"💬 Özel mesaj kuyruğa alındı: {from_user} -> {to_user}")
        
    except Exception as e:
        print(f"❌ Özel mesaj hatası: {str(e)}")

@socketio.on('voice_message')
def handle_voice(data):
    """Sesli mesaj işleme"""
    try:
        now = datetime.now(TR_TZ)
        room_name = data.get('room', 'genel')
        
        data.update({
            'time': now.strftime("%H:%M:%S"), 
            'full_date': now.strftime("%d.%m.%Y %H:%M:%S"),
            'is_voice': True, 
            'ai_result': {
                'priority': 'ORTA', 
                'category': 'SESLİ MESAJ', 
                'confidence': 0.5,
                'urgency_score': 50
            }
        })
        
        # Veritabanına kaydet
        conn = sqlite3.connect('myf_crisis.db')
        c = conn.cursor()
        c.execute('''INSERT INTO messages (username, message_type, content, priority, category, room)
                     VALUES (?, ?, ?, ?, ?, ?)''',
                  (data.get('username'), 'voice', '[VOICE]', 'ORTA', 'SESLİ MESAJ', room_name))
        conn.commit()
        conn.close()
        
        messages_history.append(data)
        emit('message', data, room=room_name)
        
        print(f"🎤 [{room_name}] Sesli mesaj: {data.get('username')}")
        
    except Exception as e:
        print(f"❌ Sesli mesaj hatası: {str(e)}")

@socketio.on('emergency_alert')
def handle_emergency_alert(data):
    """Acil durum bildirimi - Detaylı"""
    try:
        username = data.get('username', 'Bilinmeyen')
        phone = data.get('phone', 'Belirtilmedi')
        situation = data.get('situation', 'Belirtilmedi')
        peopleCount = data.get('peopleCount', '1')
        coords = data.get('coords', {})
        timestamp = data.get('timestamp', datetime.now(TR_TZ).isoformat())
        deviceInfo = data.get('deviceInfo', {})
        
        client_ip = request.environ.get('HTTP_X_FORWARDED_FOR', request.environ.get('REMOTE_ADDR', 'Bilinmiyor'))
        
        emergency_data = {
            'username': username,
            'phone': phone,
            'situation': situation,
            'peopleCount': peopleCount,
            'coords': coords,
            'timestamp': timestamp,
            'deviceInfo': deviceInfo,
            'clientIP': client_ip
        }
        
        # Veritabanına kaydet
        conn = sqlite3.connect('myf_crisis.db')
        c = conn.cursor()
        c.execute('''INSERT INTO messages (username, message_type, content, priority, category, 
                                          latitude, longitude)
                     VALUES (?, ?, ?, ?, ?, ?, ?)''',
                  (username, 'emergency', f'{situation} - {peopleCount} kişi - Tel: {phone}', 
                   'KRİTİK', 'ACİL DURUM', coords.get('lat'), coords.get('lng')))
        conn.commit()
        conn.close()
        
        # Broadcast
        emit('emergency_alert', emergency_data, broadcast=True)
        
        stats['enkaz'] += 1
        emit('update_stats', stats, broadcast=True)
        
        print(f"{'='*70}")
        print(f"🚨 ACİL DURUM BİLDİRİMİ")
        print(f"{'='*70}")
        print(f"👤 İsim: {username}")
        print(f"📱 Telefon: {phone}")
        print(f"📝 Durum: {situation}")
        print(f"👥 Kişi Sayısı: {peopleCount}")
        print(f"📍 Konum: {coords.get('lat', 'N/A')}, {coords.get('lng', 'N/A')}")
        print(f"{'='*70}")
        
    except Exception as e:
        print(f"❌ Acil durum hatası: {str(e)}")

@socketio.on('create_task')
def handle_create_task(data):
    """Görev oluşturma (Yetkililer için)"""
    try:
        task_type = data.get('type')
        description = data.get('description')
        assigned_to = data.get('assigned_to')
        priority = data.get('priority', 'ORTA')
        coords = data.get('coords', {})
        created_by = data.get('created_by')
        
        conn = sqlite3.connect('myf_crisis.db')
        c = conn.cursor()
        c.execute('''INSERT INTO tasks (assigned_to, task_type, description, priority, 
                                       latitude, longitude, created_by)
                     VALUES (?, ?, ?, ?, ?, ?, ?)''',
                  (assigned_to, task_type, description, priority,
                   coords.get('lat'), coords.get('lng'), created_by))
        task_id = c.lastrowid
        conn.commit()
        conn.close()
        
        stats['aktif_gorev'] += 1
        emit('update_stats', stats, broadcast=True)
        
        # Atanan kişiye bildirim gönder
        emit('task_assigned', {
            'task_id': task_id,
            'type': task_type,
            'description': description,
            'priority': priority
        }, broadcast=True)
        
        print(f"📋 Yeni görev oluşturuldu: {task_type} -> {assigned_to}")
        
    except Exception as e:
        print(f"❌ Görev oluşturma hatası: {str(e)}")

@socketio.on('update_task_status')
def handle_update_task(data):
    """Görev durumu güncelleme"""
    try:
        task_id = data.get('task_id')
        status = data.get('status')
        
        conn = sqlite3.connect('myf_crisis.db')
        c = conn.cursor()
        
        if status == 'completed':
            c.execute('''UPDATE tasks SET status = ?, completed_at = CURRENT_TIMESTAMP 
                        WHERE id = ?''', (status, task_id))
            stats['aktif_gorev'] -= 1
            stats['tamamlanan_gorev'] += 1
        else:
            c.execute('UPDATE tasks SET status = ? WHERE id = ?', (status, task_id))
        
        conn.commit()
        conn.close()
        
        emit('update_stats', stats, broadcast=True)
        emit('task_status_updated', {'task_id': task_id, 'status': status}, broadcast=True)
        
        print(f"✅ Görev güncellendi: ID {task_id} -> {status}")
        
    except Exception as e:
        print(f"❌ Görev güncelleme hatası: {str(e)}")

@socketio.on('update_resource')
def handle_update_resource(data):
    """Kaynak durumu güncelleme (ambulans, UMKE vb.)"""
    try:
        resource_id = data.get('id')
        status = data.get('status')
        coords = data.get('coords', {})
        
        conn = sqlite3.connect('myf_crisis.db')
        c = conn.cursor()
        c.execute('''UPDATE resources 
                     SET status = ?, latitude = ?, longitude = ?, updated_at = CURRENT_TIMESTAMP 
                     WHERE id = ?''',
                  (status, coords.get('lat'), coords.get('lng'), resource_id))
        conn.commit()
        conn.close()
        
        emit('resource_updated', data, broadcast=True)
        print(f"🚑 Kaynak güncellendi: ID {resource_id} -> {status}")
        
    except Exception as e:
        print(f"❌ Kaynak güncelleme hatası: {str(e)}")

@socketio.on('broadcast_message')
def handle_broadcast(data):
    """Toplu mesaj gönderme (Yetkililer için)"""
    try:
        message = data.get('message')
        target_group = data.get('target', 'all')  # 'all', 'city:Istanbul' vb.
        sender = data.get('sender')
        
        broadcast_data = {
            'username': f'📢 YETKİLİ: {sender}',
            'text': message,
            'time': datetime.now(TR_TZ).strftime("%H:%M:%S"),
            'ai_result': {'priority': 'NORMAL', 'category': 'TOPLU MESAJ'},
            'is_broadcast': True
        }
        
        if target_group == 'all':
            emit('message', broadcast_data, broadcast=True)
        else:
            # Belirli gruba gönder
            emit('message', broadcast_data, room=target_group)
        
        print(f"📢 Toplu mesaj gönderildi: {sender} -> {target_group}")
        
    except Exception as e:
        print(f"❌ Toplu mesaj hatası: {str(e)}")

@socketio.on('add_zone')
def handle_add_zone(data):
    """Güvenli/Tehlikeli bölge ekleme"""
    try:
        zone_type = data.get('type')  # 'safe' veya 'danger'
        name = data.get('name')
        description = data.get('description')
        coords = data.get('coords')
        radius = data.get('radius', 500)
        
        conn = sqlite3.connect('myf_crisis.db')
        c = conn.cursor()
        c.execute('''INSERT INTO zones (zone_type, name, description, latitude, longitude, radius)
                     VALUES (?, ?, ?, ?, ?, ?)''',
                  (zone_type, name, description, coords['lat'], coords['lng'], radius))
        zone_id = c.lastrowid
        conn.commit()
        conn.close()
        
        emit('zone_added', {
            'id': zone_id,
            'type': zone_type,
            'name': name,
            'coords': coords,
            'radius': radius
        }, broadcast=True)
        
        print(f"🗺️ Yeni bölge eklendi: {name} ({zone_type})")
        
    except Exception as e:
        print(f"❌ Bölge ekleme hatası: {str(e)}")

@app.errorhandler(404)
def not_found(e):
    return "Sayfa bulunamadı", 404

@app.errorhandler(500)
def internal_error(e):
    return "Sunucu hatası", 500

if __name__ == '__main__':
    print("="*70)
    print("🚨 MYF AI - GELİŞMİŞ KRİZ YÖNETİM SİSTEMİ v2.0")
    print("="*70)
    print("📡 Sunucu başlatılıyor...")
    print(f"🌐 Ana Adres: http://0.0.0.0:5000")
    print(f"🔐 Admin Panel: http://0.0.0.0:5000/admin")
    print(f"🔐 Yetkili şifresi: myf123")
    print("="*70)
    print("✨ YENİ ÖZELLİKLER:")
    print("  - Grup sohbet odaları")
    print("  - Özel mesajlaşma")
    print("  - Görev yönetimi")
    print("  - Kaynak takibi")
    print("  - Isı haritası")
    print("  - Güvenli/Tehlikeli bölgeler")
    print("  - İstatistiksel dashboard")
    print("  - Offline mesaj kuyruğu")
    print("  - Çoklu dil desteği")
    print("="*70)
    
    try:
        socketio.run(app, host='0.0.0.0', port=5000, debug=False)
    except Exception as e:
        print(f"❌ Sunucu başlatma hatası: {str(e)}")
