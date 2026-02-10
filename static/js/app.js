// MYF AI v2.0 - Gelişmiş Kriz Yönetim Sistemi
const socket = io();

// Global değişkenler
let user = '';
let isAuth = false;
let lastCoords = null;
let userLocation = { city: '', district: '' };
let currentRoom = 'genel';
let map = null;
let markersLayer = null;
let heatLayer = null;
let allMarkers = [];
let emergencyMarkers = {};
let currentFilter = 'HEPSI';
let showingHeatmap = false;
let mediaRecorder = null;
let audioChunks = [];
let camStream = null;
let charts = {
    priority: null,
    hourly: null
};

// Offline support
let offlineQueue = [];
let isOnline = navigator.onLine;

// GİRİŞ FONKSİYONU - DÜZELTİLMİŞ
async function login(authMode) {
    const nameInput = document.getElementById('name-in');
    
    // Element kontrolü
    if (!nameInput) {
        console.error('❌ name-in elementi bulunamadı!');
        alert('⚠️ Giriş formu yüklenemedi. Sayfayı yenileyin.');
        return;
    }
    
    const username = nameInput.value.trim();
    
    if (!username) {
        alert('⚠️ Lütfen isminizi girin');
        return;
    }
    
    // Yetkili kontrolü
    if (authMode) {
        const passInput = document.getElementById('auth-pass');
        
        if (!passInput) {
            console.error('❌ auth-pass elementi bulunamadı!');
            alert('⚠️ Şifre alanı yüklenemedi.');
            return;
        }
        
        const password = passInput.value;
        
        if (!password) {
            alert('⚠️ Şifre girin');
            return;
        }
        
        // Şifre doğrulama
        socket.emit('verify_auth', { password });
        
        socket.once('auth_response', (data) => {
            if (data.success) {
                isAuth = true;
                proceedLogin(username);
            } else {
                alert('❌ Hatalı şifre!');
            }
        });
    } else {
        proceedLogin(username);
    }
}

function proceedLogin(username) {
    user = username;
    
    // Profil bilgilerini topla (elementler varsa)
    const profile = {
        blood_type: getElementValue('blood-type', ''),
        medical_info: getElementValue('medical-info', ''),
        emergency_contact: getElementValue('emergency-contact', ''),
        language: 'tr'
    };
    
    // UI değişimi - element kontrolü ile
    const authScreen = document.getElementById('auth-screen');
    if (authScreen) {
        authScreen.style.display = 'none';
    } else {
        console.warn('⚠️ auth-screen elementi bulunamadı');
    }
    
    const chatContainer = document.querySelector('.chat-container');
    if (chatContainer) {
        chatContainer.style.display = 'flex';
    } else {
        console.error('❌ chat-container elementi bulunamadı!');
        alert('⚠️ Chat arayüzü yüklenemedi. Sayfayı yenileyin.');
        return;
    }
    
    // Yetkili paneli göster
    if (isAuth) {
        const adminToggle = document.getElementById('admin-toggle');
        if (adminToggle) {
            adminToggle.style.display = 'block';
        }
    }
    
    // Socket kayıt
    socket.emit('register', { 
        username: user, 
        is_auth: isAuth,
        profile: profile
    });
    
    // GPS başlat
    updateGPS();
    setInterval(updateGPS, 30000); // Her 30 saniyede güncelle
    
    // Offline queue kontrolü
    checkOfflineQueue();
    
    showToast('✅', 'Giriş Başarılı', `Hoş geldiniz, ${user}!`, 'success');
}

// YARDIMCI FONKSİYON - Element değeri güvenli şekilde al
function getElementValue(elementId, defaultValue = '') {
    const element = document.getElementById(elementId);
    if (element) {
        return element.value || defaultValue;
    }
    console.warn(`⚠️ ${elementId} elementi bulunamadı, varsayılan değer kullanılıyor`);
    return defaultValue;
}

// GPS FONKSİYONLARI
function updateGPS() {
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            async (position) => {
                lastCoords = {
                    lat: position.coords.latitude,
                    lng: position.coords.longitude,
                    accuracy: position.coords.accuracy
                };
                
                // Reverse geocoding
                try {
                    const response = await fetch(
                        `https://nominatim.openstreetmap.org/reverse?format=json&lat=${lastCoords.lat}&lon=${lastCoords.lng}`
                    );
                    const data = await response.json();
                    
                    userLocation = {
                        city: data.address.city || data.address.town || data.address.village || 'Bilinmiyor',
                        district: data.address.suburb || data.address.district || 'Merkez'
                    };
                    
                    // Sunucuya gönder
                    socket.emit('update_location', {
                        username: user,
                        city: userLocation.city,
                        district: userLocation.district,
                        coords: lastCoords
                    });
                    
                    console.log('📍 Konum güncellendi:', userLocation);
                } catch (err) {
                    console.error('Geocoding hatası:', err);
                }
            },
            (error) => {
                console.warn('GPS hatası:', error);
                lastCoords = { lat: 41.0082, lng: 28.9784, accuracy: 10000 }; // İstanbul default
            },
            { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
        );
    }
}

// HARİTA FONKSİYONLARI
function initMap() {
    if (map) return;
    
    map = L.map('map').setView([41.0082, 28.9784], 7);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap'
    }).addTo(map);
    
    markersLayer = L.layerGroup().addTo(map);
    
    console.log('🗺️ Harita başlatıldı');
}

function toggleMap() {
    const panel = document.getElementById('map-panel');
    if (!panel) {
        console.error('❌ map-panel elementi bulunamadı!');
        return;
    }
    
    panel.style.display = panel.style.display === 'flex' ? 'none' : 'flex';
    
    if (panel.style.display === 'flex') {
        if (!map) initMap();
        
        setTimeout(() => {
            map.invalidateSize();
            if (lastCoords) {
                map.setView([lastCoords.lat, lastCoords.lng], 13);
            }
        }, 300);
    }
}

function toggleHeatmap() {
    showingHeatmap = !showingHeatmap;
    
    if (showingHeatmap) {
        loadHeatmapData();
    } else {
        if (heatLayer) {
            map.removeLayer(heatLayer);
        }
    }
}

async function loadHeatmapData() {
    try {
        const response = await fetch('/api/heatmap');
        const data = await response.json();
        
        const heatData = data.map(point => [point.lat, point.lng, point.weight]);
        
        if (heatLayer) {
            map.removeLayer(heatLayer);
        }
        
        heatLayer = L.heatLayer(heatData, {
            radius: 25,
            blur: 15,
            maxZoom: 17,
            gradient: {
                0.0: 'blue',
                0.5: 'yellow',
                1.0: 'red'
            }
        }).addTo(map);
        
        showToast('🔥', 'Isı Haritası', 'Yoğunluk haritası yüklendi', 'info');
    } catch (err) {
        console.error('Heatmap yükleme hatası:', err);
    }
}

function applyMapFilter(type) {
    currentFilter = type;
    markersLayer.clearLayers();
    
    document.querySelectorAll('.map-filter-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // event.target yerine güvenli erişim
    if (event && event.target) {
        event.target.classList.add('active');
    }
    
    allMarkers.forEach(m => {
        if (type === 'HEPSI' || m.status === type) {
            markersLayer.addLayer(m.marker);
        }
    });
}

function focusLoc(lat, lng) {
    if (!map) initMap();
    
    const panel = document.getElementById('map-panel');
    if (panel) {
        // Haritayı aç
        panel.style.display = 'flex';
        
        setTimeout(() => {
            map.invalidateSize();
            map.setView([lat, lng], 16);
        }, 300);
    }
}

// İSTATİSTİK FONKSİYONLARI
function toggleStats() {
    const panel = document.getElementById('stats-panel');
    if (!panel) {
        console.error('❌ stats-panel elementi bulunamadı!');
        return;
    }
    
    panel.classList.toggle('open');
    
    if (panel.classList.contains('open')) {
        loadStatistics();
    }
}

async function loadStatistics() {
    try {
        const response = await fetch('/api/statistics');
        const data = await response.json();
        
        // Priority chart
        const priorityData = data.priority_distribution;
        if (charts.priority) charts.priority.destroy();
        
        const ctx1 = document.getElementById('priorityChart');
        if (!ctx1) {
            console.error('❌ priorityChart elementi bulunamadı!');
            return;
        }
        
        charts.priority = new Chart(ctx1.getContext('2d'), {
            type: 'pie',
            data: {
                labels: Object.keys(priorityData),
                datasets: [{
                    data: Object.values(priorityData),
                    backgroundColor: ['#ef4444', '#f59e0b', '#22c55e']
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom' }
                }
            }
        });
        
        console.log('📊 İstatistikler yüklendi');
    } catch (err) {
        console.error('İstatistik yükleme hatası:', err);
    }
}

// ACİL DURUM
function sendEmergency() {
    const phone = prompt('📞 Telefon numaranız:');
    const situation = prompt('📝 Durumunuzu kısaca açıklayın:');
    const peopleCount = prompt('👥 Kaç kişisiniz?', '1');
    
    if (phone && situation) {
        socket.emit('emergency', {
            username: user,
            phone: phone,
            situation: situation,
            peopleCount: peopleCount || 1,
            coords: lastCoords,
            timestamp: Date.now()
        });
        
        showToast('🚨', 'ACİL DURUM', 'Yardım çağrınız gönderildi!', 'emergency');
    }
}

// MESAJ GÖNDERME FONKSİYONU
function sendMsg() {
    const input = document.getElementById('msg-in');
    if (!input) {
        console.error('❌ msg-in elementi bulunamadı!');
        return;
    }
    
    const text = input.value.trim();
    
    if (!text) return;
    
    if (isOnline) {
        socket.emit('message', {
            username: user,
            text: text,
            coords: lastCoords,
            location: userLocation,
            room: currentRoom
        });
        console.log('📤 Mesaj gönderildi:', text);
    } else {
        // Offline - kuyruğa ekle
        offlineQueue.push({
            username: user,
            text: text,
            coords: lastCoords,
            timestamp: Date.now()
        });
        showToast('📶', 'Offline', 'Mesaj kuyruğa eklendi', 'warning');
    }
    
    input.value = '';
}

// HAZIR MESAJ GÖNDERME
function sendQuick(text) {
    if (!text) return;
    
    if (isOnline) {
        socket.emit('message', {
            username: user,
            text: text,
            coords: lastCoords,
            location: userLocation,
            room: currentRoom
        });
        console.log('📤 Hızlı mesaj gönderildi:', text);
    } else {
        offlineQueue.push({
            username: user,
            text: text,
            coords: lastCoords,
            timestamp: Date.now()
        });
        showToast('📶', 'Offline', 'Mesaj kuyruğa eklendi', 'warning');
    }
}

function shareLoc() {
    if (lastCoords) {
        const text = `📍 Konum paylaşıldı (${lastCoords.lat.toFixed(4)}, ${lastCoords.lng.toFixed(4)})`;
        socket.emit('message', {
            username: user,
            text: text,
            coords: lastCoords,
            location: userLocation,
            room: currentRoom
        });
        console.log('📤 Konum paylaşıldı');
    } else {
        alert('⚠️ Konum bilgisi alınamadı');
        updateGPS();
    }
}

// SES KAYIT
async function startRecord(event) {
    if (event) event.preventDefault();
    
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];
        
        mediaRecorder.ondataavailable = e => audioChunks.push(e.data);
        
        mediaRecorder.onstop = () => {
            const blob = new Blob(audioChunks, { type: 'audio/ogg; codecs=opus' });
            const reader = new FileReader();
            reader.readAsDataURL(blob);
            reader.onloadend = () => {
                socket.emit('voice_message', {
                    username: user,
                    audio: reader.result,
                    coords: lastCoords,
                    room: currentRoom
                });
            };
            audioChunks = [];
            stream.getTracks().forEach(track => track.stop());
        };
        
        mediaRecorder.start();
        
        const recordBtn = document.getElementById('record-btn');
        if (recordBtn) {
            recordBtn.classList.add('rec-active');
        }
    } catch (err) {
        alert('🎤 Mikrofon erişimi reddedildi');
        console.error(err);
    }
}

function stopRecord(event) {
    if (event) event.preventDefault();
    
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
        
        const recordBtn = document.getElementById('record-btn');
        if (recordBtn) {
            recordBtn.classList.remove('rec-active');
        }
    }
}

// KAMERA
async function openCamera() {
    try {
        camStream = await navigator.mediaDevices.getUserMedia({
            video: { facingMode: 'environment' }
        });
        
        const preview = document.getElementById('cam-preview');
        const cameraUI = document.getElementById('camera-ui');
        
        if (preview && cameraUI) {
            preview.srcObject = camStream;
            cameraUI.style.display = 'flex';
        } else {
            console.error('❌ Kamera UI elementleri bulunamadı!');
        }
    } catch (err) {
        alert('📷 Kamera erişimi reddedildi');
        console.error(err);
    }
}

function closeCamera() {
    if (camStream) {
        camStream.getTracks().forEach(t => t.stop());
    }
    
    const cameraUI = document.getElementById('camera-ui');
    if (cameraUI) {
        cameraUI.style.display = 'none';
    }
}

function capturePhoto() {
    const video = document.getElementById('cam-preview');
    if (!video) {
        console.error('❌ cam-preview elementi bulunamadı!');
        return;
    }
    
    const canvas = document.createElement('canvas');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext('2d').drawImage(video, 0, 0);
    
    const imgData = canvas.toDataURL('image/jpeg', 0.7);
    socket.emit('message', {
        username: user,
        text: `<img src="${imgData}" class="chat-img" onclick="window.open(this.src)">`,
        coords: lastCoords,
        room: currentRoom
    });
    
    console.log('📤 Fotoğraf gönderildi');
    closeCamera();
}

// TOAST BİLDİRİMLER
function showToast(icon, title, message, type) {
    const toast = document.getElementById('toast');
    if (!toast) {
        console.warn('⚠️ toast elementi bulunamadı');
        return;
    }
    
    toast.innerHTML = `
        <div style="font-size: 1.5rem;">${icon}</div>
        <div>
            <strong>${title}</strong>
            <div style="font-size: 0.85rem; opacity: 0.9;">${message}</div>
        </div>
    `;
    
    toast.style.display = 'flex';
    toast.style.gap = '10px';
    toast.style.alignItems = 'center';
    
    setTimeout(() => {
        toast.style.display = 'none';
    }, 4000);
}

// OFFLINE QUEUE
function checkOfflineQueue() {
    if (offlineQueue.length > 0 && isOnline) {
        offlineQueue.forEach(msg => {
            socket.emit('message', msg);
        });
        showToast('✅', 'Gönderildi', `${offlineQueue.length} mesaj gönderildi`, 'success');
        offlineQueue = [];
    }
}

// NETWORK STATUS
window.addEventListener('online', () => {
    isOnline = true;
    showToast('✅', 'Çevrimiçi', 'Bağlantı geri geldi', 'success');
    checkOfflineQueue();
});

window.addEventListener('offline', () => {
    isOnline = false;
    showToast('📶', 'Çevrimdışı', 'Bağlantı kesildi', 'warning');
});

// SOCKET EVENTS
socket.on('message', (data) => {
    const messagesDiv = document.getElementById('messages');
    if (!messagesDiv) {
        console.error('❌ messages elementi bulunamadı!');
        return;
    }
    
    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';
    
    if (data.username === user) {
        bubble.classList.add('my-message');
    }
    
    const ai = data.ai_result || {};
    const coords = data.coords || {};
    const location = data.location || {};
    
    // Tarih/saat formatı
    const timeStr = data.time || new Date().toLocaleTimeString('tr-TR', { 
        hour: '2-digit', 
        minute: '2-digit' 
    });
    const dateStr = data.full_date || new Date().toLocaleString('tr-TR', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
    
    // Konum paylaşımı mı kontrol et
    const isLocationShare = data.text && data.text.includes('📍 Konum paylaşıldı');
    
    let content = `
        ${ai.priority ? `<div class="ai-badge prio-${ai.priority}">${ai.priority} - ${ai.category || 'Genel'}</div>` : ''}
        <strong>${data.username}</strong>
        ${location.city || location.district ? `<small style="opacity: 0.7; display: block;">📍 ${location.city || ''}${location.district ? ' / ' + location.district : ''}</small>` : ''}
        <div style="margin: 5px 0;">${data.text}</div>
        <small style="opacity: 0.6;" title="${dateStr}">${timeStr}</small>
    `;
    
    if (coords.lat && coords.lng) {
        content += ` <button class="loc-tag" onclick="focusLoc(${coords.lat}, ${coords.lng})">📍 Haritada Göster</button>`;
        
        // Haritaya marker ekle
        if (map) {
            let markerColor = '#22c55e'; // Default yeşil
            
            // Konum paylaşımı için mavi, önceliğe göre renklendir
            if (isLocationShare) {
                markerColor = '#38bdf8'; // Cyan/Mavi
            } else if (ai.priority) {
                markerColor = ai.priority === 'KRİTİK' ? '#ef4444' :
                              ai.priority === 'ORTA' ? '#f59e0b' : 
                              ai.priority === 'DÜŞÜK' ? '#3b82f6' : '#22c55e';
            }
            
            const marker = L.circleMarker([coords.lat, coords.lng], {
                radius: isLocationShare ? 10 : 8,
                fillColor: markerColor,
                color: '#fff',
                weight: 2,
                opacity: 1,
                fillOpacity: 0.8,
                className: isLocationShare ? 'new-marker' : ''
            }).bindPopup(`
                <div style="min-width: 200px;">
                    <h3 style="margin: 0 0 8px 0; color: ${markerColor};">${isLocationShare ? '📍 KONUM' : (ai.priority || 'MESAJ')}</h3>
                    <strong style="font-size: 1.1em;">${data.username}</strong><br>
                    ${!isLocationShare ? `<span style="color: #666; font-size: 0.9em;">${ai.category || 'Genel'}</span><br>` : ''}
                    ${location.city || location.district ? `<span style="color: #888; font-size: 0.85em;">📍 ${location.city || ''}${location.district ? ' / ' + location.district : ''}</span><br>` : ''}
                    <hr style="margin: 8px 0; border: none; border-top: 1px solid #ddd;">
                    <p style="margin: 8px 0;">${data.text.substring(0, 150)}${data.text.length > 150 ? '...' : ''}</p>
                    <small style="color: #999;">${dateStr}</small>
                </div>
            `);
            
            allMarkers.push({ marker, status: ai.priority || 'KONUM', timestamp: Date.now() });
            if (currentFilter === 'HEPSI' || currentFilter === ai.priority || isLocationShare) {
                markersLayer.addLayer(marker);
            }
            
            // Konum paylaşımı için 2 dakika sonra yanıp sönmeyi durdur
            if (isLocationShare) {
                setTimeout(() => {
                    const markerElement = marker._path;
                    if (markerElement) {
                        markerElement.classList.remove('new-marker');
                    }
                }, 120000); // 2 dakika
            }
        }
    }
    
    if (data.is_voice && data.audio) {
        content += `<audio controls src="${data.audio}" style="width: 100%; margin-top: 8px;"></audio>`;
    }
    
    bubble.innerHTML = content;
    messagesDiv.appendChild(bubble);
    messagesDiv.scrollTop = messagesDiv.scrollHeight;
});

socket.on('emergency_alert', (data) => {
    showToast('🚨', 'ACİL DURUM!', `${data.username} acil yardım bekliyor!`, 'emergency');
    
    if (!map) initMap();
    
    const coords = data.coords;
    const emergencyTime = new Date(data.timestamp || Date.now()).toLocaleString('tr-TR', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });
    
    const icon = L.divIcon({
        html: `<div style="
            background: #ef4444;
            width: 40px;
            height: 40px;
            border-radius: 50%;
            border: 4px solid white;
            box-shadow: 0 0 40px #ef4444;
            animation: emergencyMarkerPulse 0.8s ease-in-out infinite;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 20px;
        ">🚨</div>`,
        className: 'emergency-marker',
        iconSize: [40, 40]
    });
    
    const marker = L.marker([coords.lat, coords.lng], { icon })
        .bindPopup(`
            <div style="min-width: 250px;">
                <h3 style="color: #ef4444; margin: 0 0 10px 0; font-size: 1.2em;">🚨 ACİL DURUM</h3>
                <div style="background: #fee2e2; padding: 10px; border-radius: 6px; margin-bottom: 10px;">
                    <strong style="font-size: 1.1em;">👤 ${data.username}</strong><br>
                    <strong>📞 Telefon:</strong> ${data.phone || 'Belirtilmemiş'}<br>
                    <strong>👥 Kişi Sayısı:</strong> ${data.peopleCount || 1}
                </div>
                <div style="margin: 10px 0;">
                    <strong style="color: #dc2626;">📝 Durum:</strong><br>
                    <p style="margin: 5px 0; padding: 8px; background: #fef2f2; border-radius: 4px;">${data.situation || 'Acil yardım gerekiyor!'}</p>
                </div>
                ${coords.lat && coords.lng ? `
                    <div style="font-size: 0.85em; color: #666; margin-top: 8px;">
                        📍 ${coords.lat.toFixed(5)}, ${coords.lng.toFixed(5)}
                    </div>
                ` : ''}
                <div style="margin-top: 10px; padding-top: 10px; border-top: 1px solid #ddd;">
                    <small style="color: #999;">⏰ ${emergencyTime}</small>
                </div>
            </div>
        `).openPopup();
    
    markersLayer.addLayer(marker);
    emergencyMarkers[data.username + '_' + data.timestamp] = marker;
    
    if (map) {
        map.setView([coords.lat, coords.lng], 17);
    }
    
    // 2 dakika sonra kaldır
    setTimeout(() => {
        const markerId = data.username + '_' + data.timestamp;
        if (emergencyMarkers[markerId]) {
            markersLayer.removeLayer(emergencyMarkers[markerId]);
            delete emergencyMarkers[markerId];
        }
    }, 120000);
});

socket.on('update_stats', (stats) => {
    const stTotal = document.getElementById('st-total');
    const stEnkaz = document.getElementById('st-enkaz');
    const stTibbi = document.getElementById('st-tibbi');
    
    if (stTotal) stTotal.textContent = stats.toplam_kullanici;
    if (stEnkaz) stEnkaz.textContent = stats.enkaz;
    if (stTibbi) stTibbi.textContent = stats.tibbi;
});

socket.on('task_assigned', (data) => {
    showToast('📋', 'Yeni Görev', data.description, 'info');
});

socket.on('private_message', (data) => {
    showToast('💬', `Özel Mesaj: ${data.from}`, data.message, 'info');
});

// SAYFA YÜKLENME KONTROLÜ
document.addEventListener('DOMContentLoaded', function() {
    console.log('✅ MYF AI v2.0 yüklendi');
    console.log('🔍 HTML elementleri kontrol ediliyor...');
    
    const requiredElements = [
        'name-in',
        'auth-screen',
        'messages'
    ];
    
    requiredElements.forEach(id => {
        const element = document.getElementById(id);
        if (!element) {
            console.error(`❌ HATA: ${id} elementi bulunamadı!`);
        } else {
            console.log(`✅ ${id} elementi hazır`);
        }
    });
});
