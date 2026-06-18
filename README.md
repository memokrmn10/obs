# 🎓 OBS Sistemi — Öğrenci Bilgi Sistemi

**İleri Programlama - Proje 2**

Flask (Python) tabanlı, modern arayüzlü bir Öğrenci Bilgi Sistemi (OBS). 3 farklı kullanıcı rolüne sahiptir: **Admin**, **Akademisyen** ve **Öğrenci**.

---

## 🚀 Özellikler

- **3 Farklı Giriş Paneli**: Admin, Akademisyen, Öğrenci
- **Not Hesaplama**: Vize (%30) + Final (%40) + Proje (%20) + Sunum (%10)
- **Harf Notu**: AA, BA, BB, CB, CC, DC, DD, FD, FF skalası
- **GNO Hesaplama**: Kredi ağırlıklı genel not ortalaması
- **Devamsızlık Takibi**: Ders bazında devam durumu
- **Kullanıcı Yönetimi**: Admin üzerinden ekleme & silme
- **Ders Yönetimi**: Ders atama, akademisyen bağlama
- **Modern Tasarım**: Glassmorphism, animasyonlar, Chart.js grafikleri

## 🛠️ Teknolojiler

| Katman | Teknoloji |
|--------|-----------|
| Backend | Python, Flask, SQLAlchemy |
| Veritabanı | SQLite |
| Frontend | HTML5, CSS3, JavaScript |
| Kimlik Doğrulama | Flask-Login |
| Grafikler | Chart.js |

## 📦 Kurulum

### Gereksinimler
- Python 3.8+

### Adımlar

```bash
# 1. Repoyu klonla
git clone https://github.com/KULLANICI_ADIN/obs-sistemi.git
cd obs-sistemi

# 2. Bağımlılıkları yükle
python -m pip install -r requirements.txt

# 3. Veritabanını oluştur (demo verilerle)
python -X utf8 init_db.py

# 4. Uygulamayı başlat
python -X utf8 app.py
```

Tarayıcıda açın: **http://127.0.0.1:5000**

## 🔑 Demo Giriş Bilgileri

| Rol | Kullanıcı Adı | Şifre |
|-----|--------------|-------|
| 👑 Admin | `admin` | `admin123` |
| 🧑‍🏫 Akademisyen | `drcelik` | `hoca123` |
| 📚 Öğrenci | `std001` | `ogrenci123` |

## 📁 Proje Yapısı

```
obs_sistemi/
├── app.py                  # Ana Flask uygulaması
├── models.py               # Veritabanı modelleri
├── init_db.py              # Demo veri yükleyici
├── requirements.txt        # Python bağımlılıkları
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── macros.html
│   ├── admin/
│   ├── academic/
│   └── student/
└── static/
    ├── css/style.css
    └── js/main.js
```

## 🧮 Not Hesaplama Formülleri

**Ham Not:**
```
Ham Not = (Vize × 0.30) + (Final × 0.40) + (Proje × 0.20) + (Sunum × 0.10)
```

**GNO:**
```
GNO = Σ(Kredi × Katsayı) / Σ(Kredi)
```

| Puan | Harf | Katsayı |
|------|------|---------|
| 90-100 | AA | 4.0 |
| 85-89 | BA | 3.5 |
| 80-84 | BB | 3.0 |
| 75-79 | CB | 2.5 |
| 70-74 | CC | 2.0 |
| 65-69 | DC | 1.5 |
| 60-64 | DD | 1.0 |
| 50-59 | FD | 0.5 |
| 0-49 | FF | 0.0 |

---

*İleri Programlama - Proje 2 © 2024*
