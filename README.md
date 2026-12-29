# Döngü: Atık ve Geri Dönüşüm Takip Sistemi 

Döngü, evlerde ve küçük ofislerde oluşan atıkların türünü, miktarını, tarihini ve teslim durumunu takip etmeye yarayan bir masaüstü uygulamasıdır. Kullanıcı kayıt tutar, aylık teslim hedefi belirler ve sonuçları grafikle inceler. Veriler bilgisayarda yerel olarak saklanır, uygulama internet bağlantısı olmadan çalışır.

**Ders:** Kütahya Dumlupınar Üniversitesi, Mühendislik Fakültesi, Yazılım Mühendisliği Bölümü, Görsel Programlama Dönem Projesi (2026–2027 Güz)
**Öğrenci:** Atahan Anıl Türk
**Öğretim Elemanı:** Dr. Naciye Nur Arslan

## Temel Özellikler

- **Kayıt yönetimi:** Atık kaydı ekleme, düzenleme ve onay alarak silme.
- **Teslim takibi:** Biriktirilen atığı teslim edildi olarak işaretleme. Teslim edilen kayıt ayrı tabloya geçer, ikinci bir kayıt oluşmaz.
- **Arama ve filtreleme:** Açıklama, tür, durum ve tarih aralığına göre birlikte filtreleme.
- **Aylık özet:** Toplam atık, teslim edilen miktar, teslim oranı ve son değiştirilen kayıtlar.
- **Hedef ve grafik:** Aylık teslim hedefi, ilerleme yüzdesi, türlere göre sütun grafiği ve önceki ayla karşılaştırma.
- **CSV dışa aktarma:** Seçilen tür, durum ve tarih aralığındaki kayıtlar Türkçe karakter destekli dosyaya aktarılır.

Atık türleri: Kağıt / karton, Plastik, Cam, Metal, Organik ve Diğer. Organik ve Diğer, geri dönüşüme uygun olmayan tür olarak tanımlıdır.

## Ekranlar

| Ekran | Kod | Tasarım | Açıklama |
|---|---|---|---|
| Ana Pencere | `arayuz/ana_pencere.py` | `ui/ana_pencere.ui` | Üst başlık, sol menü ve ekran geçişleri |
| Ana Panel | `arayuz/ana_panel.py` | `ui/ana_panel.ui` | Özet kartları, hedef çubuğu, son kayıtlar |
| Atık Kayıtları | `arayuz/kayit_listesi.py` | `ui/kayit_listesi.ui` | Filtre, bekleyen ve teslim edilen tabloları |
| Kayıt Formu | `arayuz/kayit_formu.py` | `ui/kayit_formu.ui` | Yeni kayıt ve düzenleme |
| Raporlar ve Hedef | `arayuz/raporlar.py` | `ui/raporlar.ui` | Grafik, hedef, karşılaştırma ve CSV |

## İş Kuralları

- Miktar sıfırdan büyük olmalıdır.
- Kayıt ve teslim tarihi gelecekte olamaz.
- Teslim tarihi kayıt tarihinden önce olamaz.
- Geri dönüşüme uygun olmayan türler yalnızca "Geri dönüştürülemez" durumunda olabilir.
- Teslim durumu geri alınırsa (Düzenle ekranından) teslim tarihi temizlenir.
- Atık toplamı kayıt tarihine, teslim toplamı teslim tarihine göre hesaplanır.
- Her ay için tek hedef tutulur, yeniden girilirse güncellenir.
- Hedef aşılırsa gerçek yüzde yazılır, ilerleme çubuğu %100'de kalır.
- Kaydı olan bir atık türü veritabanından silinemez.

## Kurulum ve Çalıştırma

Gereken: Windows ve Python (proje Python 3.14 ile denenmiştir). İlk kurulumda kütüphaneleri indirmek için internet gerekir.

Projeyi indirin:

```
git clone https://github.com/Atahan3642/dongu.git
cd dongu
```

Git yoksa GitHub sayfasındaki **Code > Download ZIP** seçeneği kullanılabilir.

**Tek tıkla:** `baslat.bat` dosyasına çift tıklayın. (Not: ZIP ile indirilen kopyalarda veya Windows Uygulama Denetimi (Smart App Control) açık cihazlarda baslat.bat ya da yeni oluşturulan .venv içindeki Qt DLL'leri engellenebilir.)

**Terminalden:**

```
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

`dongu.db` veritabanı ilk açılışta kendiliğinden oluşur.

## Veritabanı

SQLite kullanılır. Miktarlar tam sayı gram olarak saklanır ve sorgular parametrelidir.

| Tablo | Tutulan bilgiler |
|---|---|
| `AtikTuru` | id, ad, geri dönüşüme uygunluk |
| `AtikKaydi` | id, tür, miktar, kayıt tarihi, durum, teslim tarihi, açıklama, son değişiklik |
| `AylikHedef` | id, yıl, ay, hedef |

## Sınıf Yapısı (OOP)

| Sınıf | Sorumluluğu |
|---|---|
| `AtikKaydi` | Atık kaydını temsil eder ve kuralları denetler |
| `AtikTuru` | Tür adı ve geri dönüşüme uygunluk bilgisi |
| `VeritabaniYoneticisi` | Bağlantı, tablo kurulumu ve sorgular |
| `RaporServisi` | Aylık özet, oran, ilerleme ve CSV çıktısı |
| `AnaPencere` ve ekran sınıfları | Kullanıcı etkileşimi ve mesajlar |

## Klasör Yapısı

```
dongu/
├── main.py              # Giriş noktası ve genel görünüm ayarları
├── baslat.bat           # Tek tıkla başlatma
├── requirements.txt     # Gerekli kütüphaneler
├── README.md
├── arayuz/              # Ekran sınıfları
├── ui/                  # Qt Designer dosyaları
└── veri/
    ├── modeller.py      # Sınıflar ve kurallar
    ├── veritabani.py    # SQLite işlemleri
    └── rapor_servisi.py # Hesaplamalar ve CSV
```

## Kullanılan Teknolojiler

Python 3, PyQt6, Qt Designer, SQLite (`sqlite3`), Matplotlib
