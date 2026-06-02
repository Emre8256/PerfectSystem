# 📚 Kütüphane Üyelik Sistemi - Guardian (Güvenlik Odaklı)

Bu proje, bir kütüphane üyelik sisteminde **veri bütünlüğünü** ve **güvenliğini** sağlamak amacıyla geliştirilmiş bir Python uygulamasıdır.

## 🎯 Projenin Amacı

- **Veri Doğrulama**: Üye kayıtlarının belirlenen kurallara uygunluğunu kontrol etme
- **Güvenlik Koruması**: XSS ve SQL Injection saldırılarını tespit etme
- **Karantina Sistemi**: Hatalı/şüpheli kayıtları ana tablodan ayırma
- **Gerçek Zamanlı İzleme**: Veritabanını sürekli tarayarak anlık koruma sağlama

---

## 📂 Klasör Yapısı

```
project_root/
│
├── database/
│   ├── schema.sql          # Veritabanı şema tanımları
│   ├── seed.sql             # Test verileri (temiz + hatalı örnekler)
│   └── veri_tapinagi.db     # SQLite veritabanı dosyası
│
├── src/
│   ├── db_setup.py          # Veritabanı ve tablo oluşturma scripti
│   ├── guardian.py          # 🛡️ Ana koruyucu sistem (Clu)
│   ├── simulator.py         # Sahte üye verileri üreten simülatör
│   └── temp.py              # Veritabanı özet raporu
│
├── screenshots/             # Ekran görüntüleri
│   ├── members_table.png
│   ├── quarantine_table.png
│   └── guardian_terminal.png
│
├── guardian.log             # Guardian işlem logları
├── requirements.txt         # Python bağımlılıkları
└── README.md                # Bu dosya
```

---

## 🛡️ Guardian Kontrol Kuralları

| Alan | Kural |
|------|-------|
| **Üye No** | 4-20 karakter, hem harf hem rakam içermeli |
| **Ad** | Minimum 3 karakter, rakam içeremez |
| **Soyad** | Minimum 2 karakter, rakam içeremez |
| **Email** | Geçerli format (`@` ve `.` içermeli) |
| **Telefon** | Sadece rakam, 10-11 hane |
| **XSS Koruması** | `<script>`, `<img>`, `<iframe>` vb. tespit |
| **SQL Injection** | `OR '1'='1'`, `DROP TABLE` vb. tespit |

---

## 🚀 Çalıştırma Adımları

### 1. Bağımlılıkları Yükleyin

```bash
pip install -r requirements.txt
```

### 2. Veritabanını Oluşturun

```bash
python src/db_setup.py
```

Bu komut `members` ve `quarantine_members` tablolarını oluşturur.

### 3. (İsteğe Bağlı) Test Verilerini Yükleyin

```bash
sqlite3 database/veri_tapinagi.db < database/seed.sql
```

> **Not**: Windows'ta bu komut çalışmazsa, DB Browser for SQLite kullanarak `seed.sql` dosyasını manuel olarak çalıştırabilirsiniz.

### 4. Simülatörü Başlatın

```bash
python src/simulator.py
```

Simülatör, rastgele üye kayıtları oluşturur:
- **%50** geçerli kayıt
- **%30** hatalı kayıt  
- **%20** saldırı denemesi (XSS/SQLi)

### 5. Guardian'ı Başlatın

```bash
python src/guardian.py
```

Guardian her **5 saniyede** bir veritabanını tarar ve kurallara uymayan kayıtları karantinaya alır.

---

## 🎲 Simülatör Modları

`simulator.py` dosyasında `MODE` değişkenini değiştirerek farklı senaryoları test edebilirsiniz:

```python
MODE = "mixed"    # Karma: %50 geçerli, %30 hatalı, %20 saldırı
MODE = "perfect"  # Sadece geçerli kayıtlar
MODE = "attack"   # Sadece XSS/SQL injection denemeleri
```

---

## 📊 Veritabanı Özeti

Anlık durumu görmek için:

```bash
python src/temp.py
```

Çıktı örneği:
```
📂 Veritabanı: .../database/veri_tapinagi.db

👥 members tablosu kayıt sayısı        : 82
🚨 quarantine_members kayıt sayısı    : 24

📚 Son 5 üye (members):
   (110, 'UYE45632', 'Ahmet', 'Yılmaz', 'ahmet@example.com')
   ...

🚨 Son 5 karantinaya alınan üye:
   (24, 109, 'UYE01244', 'Ali', 'Kara', 'Soyad rakam içeremez')
   ...
```

---

## 📸 Ekran Görüntüleri

### Members Tablosu (DB Browser)
![Members Tablosu](screenshots/members_table.png)

### Karantinaya Alınan Kayıtlar
![Quarantine Tablosu](screenshots/quarantine_table.png)

### Guardian Terminal Çıktısı
![Guardian Terminal](screenshots/guardian_terminal.png)

---

## 📝 Log Dosyası

Guardian tüm işlemlerini `guardian.log` dosyasına kaydeder:

```
2025-12-24 12:00:00 - INFO - Guardian başlatıldı. Tarama aralığı: 5s, DB timeout: 10s
2025-12-24 12:00:05 - WARNING - ID=45, uye_no=UYE12345 karantinaya alındı. Sebepler: Ad 3 karakterden kısa
2025-12-24 12:00:05 - INFO - Guardian tarama tamamlandı. Toplam: 82 üye, Karantina: 1, Hata: 0, Süre: 0.15s
```

---

## 🛠️ Teknolojiler

- **Python 3.x**
- **SQLite3** - Veritabanı
- **Faker** - Sahte veri üretimi (Türkçe lokalizasyon)

---

## 👥 Katkıda Bulunanlar

- Proje geliştiricileri

---

## 📄 Lisans

Bu proje eğitim amaçlı geliştirilmiştir.
