# Toki Spor Kulübü - Voleybol Takip Sistemi

Spor kulübü öğrenci takibi ve ölçüm sistemi için tam kapsamlı bir uygulama.

## Sistem Mimarisi

### Ana Bilgisayar (Windows)
- **database.py** - SQLite veritabanı yönetimi
- **server.py** - TCP server (Raspberry Pi iletişimi için)
- **gui_main.py** - Ana arayüz (öğrenci listesi, istatistikler)
- **gui_entry.py** - Veri giriş formları (öğrenci ekleme/düzenleme)
- **gui_admin.py** - Admin paneli (toplu işlemler, raporlar)
- **main.py** - Uygulama başlatıcı

### Raspberry Pi 4 (Gelecek)
- **client.py** - Network client (ana bilgisayara bağlantı)
- **lidar_driver.py** - TF Luna LiDAR sensör kontrolü
- **gui_rpi.py** - PyGame dokunmatik ekran arayüzü
- **measurement_engine.py** - Ölçüm motoru (geri sayım, veri işleme)

## Özellikler

### Ana Bilgisayar
- ✅ Öğrenci ekleme/düzenleme/silme
- ✅ Toplu öğrenci içe aktarma (CSV)
- ✅ Manuel ölçüm girişi
- ✅ Öğrenci arama ve filtreleme
- ✅ Ölçüm geçmişi görüntüleme
- ✅ En iyi dereceler takibi
- ✅ Sistem istatistikleri
- ✅ Admin paneli (toplu işlemler, raporlar)
- ✅ Veritabanı yedekleme/geri yükleme
- ✅ CSV dışa aktarma
- ✅ TCP server (WiFi iletişimi)

### Raspberry Pi (Planlanan)
- 📱 Ekran koruyucu (hareketli "Toki Spor Kulübü" yazısı)
- 🔢 Numaratör giriş sistemi
- 👤 Öğrenci doğrulama (network üzerinden)
- 📏 Boy ölçümü (5 sn + geri sayım)
- 🙌 El yüksekliği ölçümü (5 sn + geri sayım)
- 🏐 Smaç yüksekliği ölçümü (10 sn + geri sayım + 30 cm fark kontrolü)
- 📊 Tüm ölçümleri sıralı yapma
- 📡 WiFi ile ana bilgisayara bağlantı

## Kurulum

### Gereksinimler
- Python 3.8+
- Windows 10/11 (ana bilgisayar için)

### Başlatma
```bash
python main.py
```

## Network İletişim Protokolü

### Server Port
- **Port:** 5000
- **Host:** 0.0.0.0 (tüm arayüzler)

### İstek Formatı (JSON)
```json
{
    "istem": "ogrenci_sorgula",
    "ogrenci_no": "12345"
}
```

### Cevap Formatı (JSON)
```json
{
    "durum": "basarili",
    "ogrenci": {
        "id": 1,
        "ad": "Ahmet",
        "soyad": "Yılmaz",
        "ogrenci_no": "12345",
        "en_boy": 175,
        "en_el": 220,
        "en_smac": 280
    }
}
```

## Desteklenen İstekler

1. **ogrenci_sorgula** - Öğrenci numarası ile sorgulama
2. **olcum_kaydet** - Ölçüm kaydetme
3. **ogrenci_olcumleri** - Öğrenci ölçüm geçmişi
4. **en_iyi_olcumler** - En iyi dereceler
5. **ping** - Bağlantı kontrolü

## Veritabanı Şeması

### ogrenciler
- id, ogrenci_no, ad, soyad, dogum_tarihi, telefon, veli_ad, veli_telefon, adres, kayit_tarihi, notlar

### olcumler
- id, ogrenci_id, olcum_tipi, deger, olcum_tarihi, olcum_saati, basari_durumu

### seanslar
- id, ogrenci_id, seans_tarihi, seans_tipi, notlar

## Kullanım

### Öğrenci Ekleme
1. "Dosya" > "Öğrenci Ekle" menüsü
2. Bilgileri doldurun
3. "Kaydet" butonuna tıklayın

### Toplu İçe Aktarma
1. "Dosya" > "Toplu İçe Aktar" menüsü
2. CSV dosyasını seçin
3. Format: ogrenci_no,ad,soyad,dogum_tarihi,telefon,veli_ad,veli_telefon,adres,notlar

### Manuel Ölçüm Girişi
1. Öğrenciyi seçin
2. "İşlemler" > "Manuel Ölçüm Girişi" menüsü
3. Ölçüm tipi ve değeri girin
4. "Kaydet" butonuna tıklayın

### Admin Paneli
1. "Admin" > "Admin Paneli" menüsü
2. Toplu işlemler, raporlar ve ayarlar sekmeleri

## Donanım

### Ana Bilgisayar
- Windows PC
- WiFi bağlantısı

### Raspberry Pi 4
- Raspberry Pi 4 Model B
- 7" USB Dokunmatik Ekran (1024x600)
- TF Luna LiDAR Sensör
- WiFi modülü

## Geliştirme Notları

- Server ve GUI aynı anda çalışır (threading kullanılır)
- Veritabanı otomatik oluşturulur
- Tüm ölçüm kayıtları korunur (manuel silme gerekli)
- Network iletişimi JSON formatındadır
- Hata toleransı ve logging mevcuttur
