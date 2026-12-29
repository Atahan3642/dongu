# Döngü - Atık ve Geri Dönüşüm Takip Sistemi

Görsel Programlama dersi dönem projesi. Evde veya küçük ofiste oluşan
atıkları takip eden masaüstü uygulaması.

## Özellikler
- Atık kaydı ekleme, düzenleme, silme ve teslim etme
- Türe, duruma, tarihe ve açıklamaya göre filtreleme
- Aylık özet, teslim hedefi ve grafik
- Kayıtları CSV dosyasına aktarma

## Teknolojiler
Python 3, PyQt6, Qt Designer, SQLite, Matplotlib

## Çalıştırma
Python kurulu olmalıdır. `baslat.bat` dosyasına çift tıklayın ya da:

```
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

Veritabanı (`dongu.db`) ilk açılışta kendiliğinden oluşur.

## Klasörler
- `arayuz/`: ekranların kodları
- `ui/`: Qt Designer dosyaları
- `veri/`: veritabanı, sınıflar, kurallar ve hesaplamalar